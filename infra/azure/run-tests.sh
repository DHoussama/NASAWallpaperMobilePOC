#!/usr/bin/env bash
# Remote entry point; run as azureuser inside the uploaded workspace.
set -euo pipefail
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export ANDROID_HOME="$HOME/android-sdk"
export PATH="$HOME/.maestro/bin:$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
export MAESTRO_CLI_NO_ANALYTICS=true
mkdir -p results
exec > >(tee results/execution.log) 2>&1
emulator -accel-check
if adb devices | grep -q '^emulator-5554[[:space:]]'; then
  echo 'emulator-5554 is already in use; refusing to interfere with another run.' >&2
  exit 1
fi

cleanup() {
  adb -s emulator-5554 emu kill >/dev/null 2>&1 || true
}
trap cleanup EXIT
emulator -avd maestro_api33 -no-window -no-audio -no-snapshot \
  -gpu swiftshader_indirect -accel on >results/emulator.log 2>&1 &
emulator_pid=$!

# Bound both ADB discovery and boot/package-manager readiness.
timeout 180 adb -s emulator-5554 wait-for-device
deadline=$((SECONDS + 240))
until [[ "$(adb -s emulator-5554 shell getprop sys.boot_completed | tr -d '\r')" == 1 ]] &&
  adb -s emulator-5554 shell pm path android | grep -q '^package:'; do
  kill -0 "$emulator_pid" || { cat results/emulator.log; exit 1; }
  (( SECONDS < deadline )) || { echo 'Emulator boot timed out'; exit 1; }
done
adb -s emulator-5554 shell input keyevent 82
adb -s emulator-5554 install -r app.apk

maestro --udid emulator-5554 test .maestro/WallpaperTests/FeedTest.yaml \
  --format JUNIT --output results/smoke.xml --test-output-dir results/smoke --no-ansi
maestro --udid emulator-5554 test .maestro \
  --format JUNIT --output results/suite.xml --test-output-dir results/suite --no-ansi