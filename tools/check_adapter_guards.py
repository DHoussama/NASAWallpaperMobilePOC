"""Verify experimental Maestro helpers reject invalid inputs before UI actions.

Requires Maestro, a booted disposable device, and an installed app. These are
negative contract checks, not successful keyboard/permission acceptance tests.
"""
import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ("unsupported-permission", "SetPermission", ("PERMISSION=all", "PERMISSION_STATE=allow")),
    ("invalid-permission-state", "SetPermission", ("PERMISSION=camera", "PERMISSION_STATE=maybe")),
    ("invalid-keyboard-mode", "DismissKeyboard", ("KEYBOARD_DISMISS_MODE=invalid",)),
    ("missing-keyboard-mode", "DismissKeyboard", ()),
    ("missing-prompt-selectors", "RespondToPermissionPrompt", ()),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android", help="adb serial")
    parser.add_argument("--ios", help="simulator UDID")
    parser.add_argument("--app-id", required=True, help="Installed disposable app identifier")
    args = parser.parse_args()
    if not (args.android or args.ios):
        parser.error("provide --android and/or --ios")
    cli = shutil.which("maestro") or str(Path.home() / ".maestro/bin/maestro")
    env = dict(os.environ, MAESTRO_CLI_NO_ANALYTICS="true")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    failed = False
    for platform, device in (("android", args.android), ("ios", args.ios)):
        if not device:
            continue
        for name, helper, parameters in CASES:
            output = ROOT / "artifacts/maestro" / stamp / "adapter-guards" / platform / name
            output.mkdir(parents=True, exist_ok=True)
            command = [cli, "--udid", device, "test",
                       str(ROOT / ".maestro/CommonFlows" / f"{helper}.yaml"),
                       "--no-ansi", "--test-output-dir", str(output),
                       "-e", f"APP_ID={args.app_id}"]
            for parameter in parameters:
                command.extend(("-e", parameter))
            result = subprocess.run(command, cwd=ROOT, env=env, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            # Device/Java/parser failures must not count as a passing guard test.
            passed = result.returncode != 0 and "Assertion is false" in result.stdout
            print(f"{'PASS' if passed else 'FAIL'} {platform}/{name}", flush=True)
            if not passed:
                print(result.stdout, flush=True)
                failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())