"""Plan or deploy an Azure VM and run the Android suite.

Deployment requires --apply. Cleanup attempts to deallocate the VM unless
--keep-running is set. Keep local Terraform state for resource teardown.
"""
import argparse
from datetime import datetime, timezone
import ipaddress
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
INFRA = ROOT / "infra/azure"
RESOURCE_GROUP = "maestro-testing"
RESOURCE_PREFIX = "maestro-poc"
VM_NAME = f"{RESOURCE_PREFIX}-vm"


def run(command, *, capture=False, env=None, timeout=None):
    result = subprocess.run([str(x) for x in command], check=True, text=True,
                            stdout=subprocess.PIPE if capture else None,
                            env=env, timeout=timeout)
    return result.stdout.strip() if capture else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--location", default="westeurope")
    parser.add_argument("--apk", type=Path, default=ROOT / "androidApp/build/outputs/apk/debug/androidApp-debug.apk")
    parser.add_argument("--ssh-key", type=Path, default=Path.home() / ".ssh/maestro-testing_ed25519")
    parser.add_argument("--ssh-source-cidr", help="Your public IPv4 /32; otherwise discovered via api.ipify.org")
    parser.add_argument("--apply", action="store_true", help="Create billable resources and run tests")
    parser.add_argument("--accept-sdk-licenses", action="store_true")
    parser.add_argument("--keep-running", action="store_true", help="Do not deallocate; compute billing continues")
    args = parser.parse_args()
    if args.apply and not args.accept_sdk_licenses:
        parser.error("--apply requires explicit --accept-sdk-licenses")
    if not args.apk.is_file():
        parser.error(f"Build the debug APK first: {args.apk}")
    for tool in ("az", "terraform", "ssh", "scp", "ssh-keygen"):
        if not shutil.which(tool):
            parser.error(f"Required tool not found: {tool}")

    subscription = run(["az", "account", "show", "--query", "id", "-o", "tsv"], capture=True)
    if args.ssh_source_cidr:
        cidr = args.ssh_source_cidr
    else:
        with urllib.request.urlopen("https://api.ipify.org", timeout=20) as response:
            cidr = response.read().decode().strip() + "/32"
    try:
        network = ipaddress.ip_network(cidr)
    except ValueError:
        parser.error("SSH source must be a single IPv4 /32")
    if network.version != 4 or network.prefixlen != 32:
        parser.error("SSH source must be a single IPv4 /32")
    key = args.ssh_key.expanduser().resolve()
    if not key.exists():
        key.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        run(["ssh-keygen", "-t", "ed25519", "-N", "", "-f", key, "-C", "maestro-testing"])
    public_key = Path(str(key) + ".pub")
    if not public_key.is_file():
        parser.error("Matching SSH public key file is missing")

    env = dict(os.environ, TF_VAR_subscription_id=subscription,
               TF_VAR_location=args.location, TF_VAR_resource_group_name=RESOURCE_GROUP,
               TF_VAR_name=RESOURCE_PREFIX,
               TF_VAR_ssh_source_cidr=str(network), TF_VAR_ssh_public_key=public_key.read_text().strip())
    tf = ["terraform", f"-chdir={INFRA}"]
    run(tf + ["init", "-input=false"], env=env)
    run(tf + ["validate"], env=env)
    plan = INFRA / "run.tfplan"
    run(tf + ["plan", "-input=false", f"-out={plan}"], env=env)
    if not args.apply:
        print("Plan only. Review it, then use --apply --accept-sdk-licenses to deploy.")
        return 0

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = ROOT / "artifacts/azure" / stamp
    output.mkdir(parents=True)
    ssh = None
    uploaded = False
    remote_dir = f"maestro-runs/{stamp}"
    vm_args = ["--subscription", subscription, "--resource-group", RESOURCE_GROUP, "--name", VM_NAME]
    exit_code = 0
    try:
        run(tf + ["apply", "-input=false", str(plan)], env=env)
        # Terraform doesn't start an existing deallocated VM on a no-change apply.
        run(["az", "vm", "start", *vm_args], timeout=600)
        host = run(tf + ["output", "-raw", "public_ip"], capture=True, env=env)

        # Verify the host key through Azure rather than trusting the SSH network.
        host_info = json.loads(run([
            "az", "vm", "run-command", "invoke", *vm_args,
            "--command-id", "RunShellScript", "--scripts",
            "cloud-init status --wait; cat /etc/ssh/ssh_host_ed25519_key.pub", "-o", "json"
        ], capture=True, timeout=1200))
        messages = "\n".join(item.get("message", "") for item in host_info.get("value", []))
        host_key = next(line.strip() for line in messages.splitlines() if line.startswith("ssh-ed25519 "))
        known_hosts = output / "known_hosts"
        known_hosts.write_text(f"{host} {host_key}\n")
        options = ["-i", str(key), "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
                   "-o", "ConnectTimeout=15", "-o", "StrictHostKeyChecking=yes",
                   "-o", f"UserKnownHostsFile={known_hosts}"]
        ssh = ["ssh", *options, f"azureuser@{host}"]
        run(ssh + ["cloud-init status --wait && test -r /dev/kvm && test -w /dev/kvm"], timeout=900)
        bundle = output / "input.tar.gz"
        with tarfile.open(bundle, "w:gz") as archive:
            archive.add(args.apk, arcname="app.apk")
            archive.add(ROOT / ".maestro", arcname=".maestro",
                        filter=lambda info: None if "/.cache" in info.name else info)
            for name in ("setup-android.sh", "run-tests.sh"):
                archive.add(INFRA / name, arcname=name)
        run(ssh + [f"mkdir -p {remote_dir}"], timeout=60)
        run(["scp", *options, bundle, f"azureuser@{host}:{remote_dir}/input.tar.gz"], timeout=300)
        uploaded = True
        run(ssh + [f"cd {remote_dir} && tar -xzf input.tar.gz && "
               "bash setup-android.sh --accept-sdk-licenses && bash run-tests.sh"],
            timeout=2400)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, StopIteration, ValueError) as error:
        print(f"Azure run failed: {error}", flush=True)
        exit_code = 1
    finally:
        if ssh and uploaded:
            try:
                # Never leave a partial archive looking like a valid result.
                partial = output / "results.tar.gz.part"
                with partial.open("wb") as stream:
                    subprocess.run(ssh + [f"tar -czf - -C {remote_dir} results"],
                                   check=True, stdout=stream, timeout=180)
                partial.rename(output / "results.tar.gz")
            except (subprocess.SubprocessError, OSError) as error:
                print(f"Could not retrieve test results: {error}")
                exit_code = 1
        if not args.keep_running:
            try:
                run(["az", "vm", "deallocate", *vm_args], timeout=600)
            except (subprocess.SubprocessError, OSError) as error:
                print(f"WARNING: deallocation failed: {error}")
                print("Run: az vm deallocate " + " ".join(vm_args))
                exit_code = 1
        print(f"Local evidence: {output}")
        print("Disk and public IP remain billable. Retain Terraform state; destroy when finished.")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())