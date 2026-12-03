#!/usr/bin/env bash
set -euo pipefail

# Run as azureuser after cloud-init finishes. SDK licenses require explicit consent.
if [[ "${1:-}" != "--accept-sdk-licenses" ]]; then
  echo 'Review Android SDK licenses, then rerun with --accept-sdk-licenses.' >&2
  exit 1
fi
[[ "$(uname -sm)" == 'Linux x86_64' ]] || { echo 'Requires Linux x86_64.' >&2; exit 1; }
[[ -r /dev/kvm && -w /dev/kvm ]] || { echo 'KVM unavailable: check VM/security configuration and kvm group; reconnect SSH.' >&2; exit 1; }

export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export ANDROID_HOME="$HOME/android-sdk"
mkdir -p "$ANDROID_HOME/cmdline-tools"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
curl -fL --retry 3 https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip -o "$work/sdk.zip"
unzip -q "$work/sdk.zip" -d "$work"
if [[ ! -d "$ANDROID_HOME/cmdline-tools/latest" ]]; then
  mv "$work/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest"
fi
export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$JAVA_HOME/bin:$PATH"

# Avoid pipefail treating yes's expected SIGPIPE as an SDK failure.
set +o pipefail
yes | sdkmanager --sdk_root="$ANDROID_HOME" --licenses
sdk_result=${PIPESTATUS[1]}
set -o pipefail
[[ "$sdk_result" == 0 ]] || exit "$sdk_result"
sdkmanager --sdk_root="$ANDROID_HOME" 'platform-tools' 'emulator' 'system-images;android-33;google_apis;x86_64'
printf 'no\n' | avdmanager create avd --force --name maestro_api33 --package 'system-images;android-33;google_apis;x86_64'
emulator -accel-check

curl -fL --retry 3 https://get.maestro.mobile.dev -o "$work/install-maestro.sh"
MAESTRO_VERSION=2.13.0 bash "$work/install-maestro.sh"
echo 'Ready. Export Android SDK/JDK/Maestro paths in each new shell; see README.'