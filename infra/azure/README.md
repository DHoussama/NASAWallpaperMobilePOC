# Android on Azure VM

## Local automation

`tools/run_azure.py` (from the repository root) plans a deployment in West Europe,
resource group `maestro-testing`. Requires a fresh `az login` and a built debug APK.

```sh
python3 tools/run_azure.py
python3 tools/run_azure.py --apply --accept-sdk-licenses
```

The second command creates billable resources, verifies KVM, uploads local APK/
flows, installs tools, runs smoke/full tests and downloads `results.tar.gz` under
`artifacts/azure/<timestamp>/`. Uses a dedicated local SSH key and verifies the
VM host key through Azure. Existing VMs are started before use. Results are
isolated per run; overlapping runs on the same VM are not supported.
VM deallocation is attempted on completion/failure by default;
`--keep-running` opts out. Disk/IP still incur charges. Keep Terraform state.
Initial Azure run `20261203T194034Z`: smoke 1/1 and suite 6/6 passed. Later runner
cleanup changes are syntax/mock-checked only. This is Python + Bash, not PowerShell.

Small PoC: dedicated resource group, D4s_v5 Ubuntu VM (4 vCPU/16 GB), 64 GB disk,
network and static IP. SSH is key-only and restricted to your IPv4 /32.
ADB/emulator ports are not exposed. No Maestro Cloud, iOS, CI or storage service.

## Deploy locally

Requires Terraform >=1.5 and Azure CLI login with resource-creation permissions.
Copy `terraform.tfvars.example` to `terraform.tfvars` and set your region,
subscription, public IP and **public** SSH key. Never add private keys or tokens.

```sh
az login
terraform init
terraform plan -out=tfplan
terraform apply tfplan
terraform output -raw ssh_command
```

Run Terraform from this directory. Review cost/quota and plan before applying.
State is local for this first run: preserve it securely; use an Azure Blob backend
before CI/team use. No resources are created by `init` or `validate`.

## Prepare VM

SSH in, wait for initialization, then reconnect if group membership changed:

```sh
cloud-init status --wait
test -r /dev/kvm && test -w /dev/kvm
git clone https://github.com/DHoussama/NASAWallpaperMobilePOC.git
cd NASAWallpaperMobilePOC
bash infra/azure/setup-android.sh --accept-sdk-licenses
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export ANDROID_HOME="$HOME/android-sdk"
export PATH="$HOME/.maestro/bin:$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
```

The setup flag explicitly accepts Android SDK licenses. Dsv5 supports nested
virtualization, but **KVM/acceleration must pass on the actual VM**; deployment
alone is not proof. Downloads need outbound internet. Setup installs tools only.

## First test

Upload the locally built debug APK via SCP as `~/app.apk`. In one SSH session:

```sh
emulator -avd maestro_api33 -no-window -no-audio -no-snapshot -gpu swiftshader_indirect -accel on
```

In another session, export the same paths, then:

```sh
adb devices
adb -s emulator-5554 shell getprop sys.boot_completed
```

Proceed only when boot reports `1` and package manager responds:

```sh
adb -s emulator-5554 shell pm path android
adb -s emulator-5554 install -r "$HOME/app.apk"
cd ~/NASAWallpaperMobilePOC
mkdir -p artifacts/azure
maestro --udid emulator-5554 test .maestro/WallpaperTests/FeedTest.yaml --format JUNIT --output artifacts/azure/smoke.xml
maestro --udid emulator-5554 test .maestro --format JUNIT --output artifacts/azure/suite.xml --test-output-dir artifacts/azure/details
```

Tests clear app data. Copy `artifacts/azure` back via SCP.

## Costs and cleanup

Compute, disk and public IP incur charges. Use `terraform output -raw
deallocate_command` when finished; deallocation stops compute billing, **not disk
or IP charges**. `terraform destroy` removes this dedicated deployment. There is
no scheduled shutdown; the local runner deallocates on exit. Interruptions or a
failed deallocation still require checking Azure manually.

GitHub deployment later needs Azure OIDC (client/tenant/subscription IDs and
federated identity), plus remote state. GitHub secrets are repository-scoped;
this repo currently has only Maestro credentials. Do not copy Azure secrets here
until the deployment workflow is defined.

References: [Dsv5 support](https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/general-purpose/dsv5-series),
[Google emulator cloud guidance](https://github.com/google/android-emulator-container-scripts).