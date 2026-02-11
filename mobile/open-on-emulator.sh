#!/usr/bin/env bash
# Open exp://127.0.0.1:8081 on the Android emulator (Expo Go must be installed).
# Run this after: emulator is booted, Metro is running (e.g. npm run start:android-emu).

adb reverse tcp:8081 tcp:8081 2>/dev/null || true
adb shell am start -a android.intent.action.VIEW -d "exp://127.0.0.1:8081" 2>/dev/null

if [ $? -ne 0 ]; then
  echo "Could not open via adb. On the emulator: open Expo Go and enter URL: exp://127.0.0.1:8081"
fi
