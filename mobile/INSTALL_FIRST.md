# What to Install First (Libaaz Mobile App)

Install these **before** creating or running the mobile app. You can use **VS Code’s integrated terminal** (Terminal → New Terminal) or any system terminal. The **directory does not matter** for these installs; they are global.

---

## 1. Node.js (required)

- **What:** Lets you run npm and the React Native/Expo tooling.
- **Where:** Any terminal (VS Code or system), any directory.
- **How:**
  - **Option A:** Download **LTS** from [https://nodejs.org](https://nodejs.org) and install.
  - **Option B (macOS):** `brew install node`
- **Check:**  
  `node -v`   (should be v18 or higher)  
  `npm -v`    (should show a version number)

---

## 2. Expo Go on your phone (to see the app on a real device)

- **What:** App that runs your Expo project on your phone.
- **Where:** Install on your **phone** from the app store.
- **How:**
  - **iPhone:** App Store → search **“Expo Go”** → Install.
  - **Android:** Google Play → search **“Expo Go”** → Install.
- **Why:** Easiest way to “see” the app without installing Xcode or Android Studio.

---

## 3. (Optional) Watchman (macOS only – better file watching)

- **Where:** VS Code terminal or system terminal, any directory.
- **How:**  
  `brew install watchman`
- **Why:** Optional; helps React Native/Expo watch file changes. You can skip at first.

---

## 4. (Optional) iOS Simulator – only if you want to run on Mac without a phone

- **What:** Xcode (includes iOS Simulator).
- **Where:** Mac only.
- **How:**
  1. Install **Xcode** from the Mac App Store.
  2. Open Xcode once and accept the license.
  3. Install Command Line Tools:  
     `xcode-select --install`
- **Why:** Lets you run the app in a virtual iPhone on your Mac. Not required if you use Expo Go on a real phone.

---

## 5. (Optional) Android Emulator – only if you want to run on Android without a phone

- **What:** Android Studio (includes SDK and emulator).
- **Where:** Any machine (Mac/Windows/Linux).
- **How:**
  1. Download **Android Studio** from [https://developer.android.com/studio](https://developer.android.com/studio).
  2. Install and open it; complete the setup wizard (install SDK, etc.).
  3. Create a virtual device: **Device Manager** → **Create Device** → pick a phone → download a system image → Finish.
- **Why:** Lets you run the app in a virtual Android phone. Not required if you use Expo Go on a real device.

---

## Quick “minimum” setup to run and see the app

1. Install **Node.js** (step 1).
2. Install **Expo Go** on your phone (step 2).
3. Create/run the app from the **`mobile`** folder (see **How to run the app** below).

No Xcode or Android Studio is required for this. You run the app on your phone via Expo Go.

---

## Where to run commands

| Goal              | Where to run              | Directory              |
|-------------------|---------------------------|------------------------|
| Install Node      | VS Code terminal or any   | Any                    |
| Install Watchman  | VS Code terminal or any   | Any                    |
| Create app        | VS Code terminal or any   | Project root `Libaaz/` |
| Run app           | VS Code terminal or any   | `Libaaz/mobile/`       |

---

## How to run the app (after install and project setup)

**→ For one clear, final step-by-step (including tunnel and emulator): see [RUN_APP_STEP_BY_STEP.md](./RUN_APP_STEP_BY_STEP.md).**

1. **Start Django backend** (so the app can load products, cart, etc.):
   - In a terminal: `cd /Users/4star/Desktop/Libaaz` then `python manage.py runserver`.
   - Keep it running.

2. **Start Expo** (from the `mobile` folder):
   - In **another** terminal:  
     `cd /Users/4star/Desktop/Libaaz/mobile`  
     `npm install`  
     `npx expo start`
   - A QR code will appear in the terminal (and often in the browser).

3. **See the app on your phone:**
   - **iPhone:** Open the **Camera** app, point at the QR code, tap the banner → opens in Expo Go.
   - **Android:** Open **Expo Go**, tap **“Scan QR code”**, scan the QR code.
   - Make sure phone and computer are on the **same Wi‑Fi**. In the app, set the API URL to your computer’s IP (e.g. `http://192.168.1.5:8000/api`) if needed (see `mobile/README.md`).

4. **See the app on a simulator (optional):**
   - With Expo running, press **`i`** in the terminal for iOS Simulator (Mac only, Xcode installed) or **`a`** for Android Emulator (Android Studio installed).

---

## Troubleshooting: Red error screen / "PlatformConstants could not be found"

If you see a **red error screen** on the device with **`PlatformConstants` could not be found** (and a white “Libaaz” / Loading screen before it), the **Expo Go app on your phone is likely out of date** and doesn’t match this project’s React Native/Expo SDK.

**Do this first:**

1. **Update Expo Go on your phone**
   - **Android:** Play Store → search **Expo Go** → **Update** (or install if missing).
   - **iPhone:** App Store → **Expo Go** → **Update**.
   - This project uses **Expo SDK 54**; Expo Go must be the latest version that supports SDK 54.

2. **Clear Metro cache and restart**
   - In the `mobile` folder:  
     `npx expo start -c`
   - Scan the QR code again with the **updated** Expo Go.

3. **If it still fails:** Align dependencies with Expo, then restart:
   - `cd mobile`  
   - `npm install --legacy-peer-deps`  
   - `npx expo install --fix` (if it prompts, use `--legacy-peer-deps`)  
   - `npx expo start -c`

4. **Alternative:** Use a **development build** instead of Expo Go (requires Android Studio or Xcode):
   - `npx expo run:android` or `npx expo run:ios`  
   This builds a native app that matches your project and avoids Expo Go version mismatches.

---

## Summary

- **Install first:** Node.js (+ npm) and Expo Go on your phone. Optionally: Watchman (Mac), Xcode (Mac, for simulator), Android Studio (for Android emulator).
- **Terminal:** VS Code terminal or any terminal; directory only matters when you `cd` to `Libaaz` or `Libaaz/mobile` to create/run the app.
- **See the app:** Run Django, then in `mobile/` run `npx expo start` and scan the QR code with Expo Go, or use iOS/Android simulator if installed.
