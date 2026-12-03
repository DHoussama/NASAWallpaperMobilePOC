"""Run identical Maestro YAML on explicitly selected Android and iOS devices.

Requires apps already built/installed and both devices booted. Test launches reset
application data: use disposable emulator/simulator installs only.
"""
import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android", required=True, help="adb device serial")
    parser.add_argument("--ios", required=True, help="simctl device UDID")
    parser.add_argument("--repeat", type=int, default=1, help="Runs per platform (default: 1)")
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    cli = shutil.which("maestro") or str(Path.home() / ".maestro/bin/maestro")
    env = dict(os.environ, MAESTRO_CLI_NO_ANALYTICS="true", MAESTRO_CLI_ANALYSIS_NOTIFICATION_DISABLED="true")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    failed = False
    for platform, device in (("android", args.android), ("ios", args.ios)):
        for iteration in range(1, args.repeat + 1):
            output = ROOT / "artifacts/maestro" / stamp / f"{platform}-{iteration}"
            output.mkdir(parents=True, exist_ok=True)
            command = [cli, "--udid", device, "test", str(ROOT / ".maestro"),
                       "--format", "JUNIT", "--output", str(output / "report.xml"),
                       "--test-output-dir", str(output), "--no-ansi"]
            print(f"\n=== {platform} run {iteration}: {output} ===", flush=True)
            failed |= subprocess.run(command, cwd=ROOT, env=env).returncode != 0
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())