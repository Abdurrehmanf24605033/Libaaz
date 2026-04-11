# How to Run the Libaaz Mobile App (Expo)

**Run all commands from the Libaaz project root** (the folder that contains `mobile`), unless the step says “from the mobile folder”. If you are already inside `mobile`, skip any `cd mobile` in that step.

---

## Final / one command that always works (no emulator needed)

Opens the app in your **browser** — no Android emulator, no Expo Go, no “No apps connected”.

**From project root (one line):**

```bash
cd mobile && npx expo start --web
```

**If you’re already in the `mobile` folder:**

```bash
npx expo start --web
```

The app will open at `http://localhost:8081` (or the URL shown). Use this when Android keeps showing “No apps connected.” (Web dependencies `react-native-web`, `react-dom`, `@expo/metro-runtime` are already in the project; run `npm install` if you see a “web support” error.)

---

## Run on mobile (phone or simulator)

To open the app **on a phone or emulator** (not in the browser), start Expo **without** `--web`:

**From the `mobile` folder:**

```bash
npx expo start
```

When the QR code and menu appear:

| Goal | Action |
|------|--------|
| **iPhone / iPad** | Install **Expo Go** from the App Store, then open the Camera app and scan the QR code. Or press **`i`** to use the iOS Simulator (Mac with Xcode only). |
| **Android phone** | Install **Expo Go** from the Play Store, open Expo Go, and scan the QR code. |
| **Android emulator** | Press **`a`**. The emulator must have **Expo Go** installed (open Play Store inside the emulator and search for “Expo Go”). If you see “No apps connected,” install Expo Go in the emulator and try again, or use a physical Android device. |

Keep the terminal running; the app on your phone/simulator will reload when you save code.

---

## Quick start (QR code + simulator)

From project root:

```bash
cd mobile && npx expo start
```

Then press `i` for iOS simulator, `a` for Android (needs Expo Go in emulator), or `w` to open in browser.

---

## “No apps connected” / App doesn’t open on Android

If you press `a` and see **“No apps connected”** or the emulator opens but the app never loads:

1. **Android emulator:** Install **Expo Go** inside the emulator (open Play Store in the emulator and search for “Expo Go”), or use a **physical Android device** with Expo Go and scan the QR code.
2. **Easier option:** Use the **iOS Simulator** (press `i`) or **Expo web** (press `w`) — they usually connect without extra setup.
3. Wait 30–60 seconds after the emulator boots; sometimes the app connects after a short delay.

---

## If Expo Gets Stuck or Won’t Start

If `npx expo start` used to work but now hangs or fails, do these in order. **Run each command on its own** (copy one line at a time) to avoid pasting hidden characters.

### 1. Stop everything

- In the terminal where Expo is running: `Ctrl+C`.
- Close Expo Go on your phone; quit iOS Simulator or Android Emulator if open.

### 2. Kill port 8081 (from project root)

```bash
cd mobile && npx kill-port 8081
```

If that fails (e.g. “No process”), that’s fine — continue. Optional (macOS/Linux):

```bash
pkill -f "node.*expo" || true
pkill -f "node.*metro" || true
```

### 3. Clear caches and start (from project root)

Run these **one at a time**:

```bash
cd mobile
```

```bash
rm -rf .expo node_modules/.cache
```

```bash
npx expo start --clear
```

### 4. Full reinstall (if still stuck)

From project root. **One command per line:**

```bash
cd mobile
```

```bash
rm -rf node_modules .expo node_modules/.cache
```

```bash
npm install
```

```bash
npx expo start --clear
```

### 5. Watchman (macOS, optional)

If you use watchman and things still act weird:

```bash
watchman watch-del-all
```

Then from the `mobile` folder:

```bash
npx expo start --clear
```

---

## Short “start clean” (copy one line)

From **project root**:

```bash
cd mobile && npx kill-port 8081 2>/dev/null; rm -rf .expo node_modules/.cache && npx expo start --clear
```

(If you’re already in `mobile`, run: `npx kill-port 8081 2>/dev/null; rm -rf .expo node_modules/.cache && npx expo start --clear`.)

---

## Summary: why it gets stuck and how to fix it

| What happens         | What to do |
|----------------------|------------|
| Port 8081 in use     | Run `npx kill-port 8081` from the `mobile` folder (step 2). |
| Old Metro cache      | Run `npx expo start --clear` from the `mobile` folder (step 3). |
| Corrupt/bad cache    | Delete `.expo` and `node_modules/.cache`, then `npx expo start --clear`. |
| Bad node_modules     | `rm -rf node_modules`, then `npm install`, then `npx expo start --clear`. |
| Watchman issues      | `watchman watch-del-all`, then start again. |

Using **`npx expo start --clear`** when you reopen the project helps avoid “it worked before, now it doesn’t”.

---

## Run on web (Expo web)

From project root:

```bash
cd mobile && npx expo start --web
```

This opens the **React Native / Expo** app in the browser, not the Django website.

---

## NPM scripts (run from the `mobile` folder)

- `npm start` — same as `npx expo start`
- `npm run start:clear` — start with cache clear
- `npm run start:tunnel` — start with tunnel (for devices on another network)
- `npm run web` — `npx expo start --web`

---

## Note about `npm install`

The broken `expo-av` patch was removed so `npm install` and `patch-package` complete successfully. If you see an expo-av version warning in the Expo output, you can ignore it for now or later run `npx expo install expo-av` to align versions.
