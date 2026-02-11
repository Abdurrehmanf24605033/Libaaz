#!/usr/bin/env bash
# Start Metro so the Android emulator can connect reliably.
# Run this with the emulator already booted (or boot it after Metro starts).

cd "$(dirname "$0")"

# Forward emulator's port 8081 to host's 8081 (so exp://127.0.0.1:8081 works in emulator)
if command -v adb >/dev/null 2>&1; then
  adb reverse tcp:8081 tcp:8081 2>/dev/null || true
fi

# Use 127.0.0.1 so when the emulator opens this URL, adb reverse sends it to the host
export REACT_NATIVE_PACKAGER_HOSTNAME=127.0.0.1
export EXPO_OFFLINE=1
exec npx expo start --offline "$@"
