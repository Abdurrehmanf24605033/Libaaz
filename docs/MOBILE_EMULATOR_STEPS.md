# Libaaz Mobile App – Run on Emulator (Expo SDK 54 + Expo Go)

This guide walks you through running the Libaaz mobile app on your Android or iOS emulator using **Expo SDK 54** and **Expo Go**.

---

## Prerequisites

- **Node.js 20.19+** (required for Expo SDK 54)
- **Expo Go** on your device/emulator (scan QR code to open the app)
- **Django backend** running (Libaaz web project)
- **Android**: Android Studio with emulator (install **Expo Go** from Play Store inside emulator)
- **iOS**: Xcode with iOS Simulator (Mac only) — Expo Go included in simulator

---

## Step 1: Start the Django Backend

From the **Libaaz project root**:

```bash
cd /Users/4star/Desktop/Libaaz
source venv/bin/activate   # or: . venv/bin/activate
python manage.py runserver 0.0.0.0:8000
```

- `0.0.0.0` makes the server reachable from the emulator.
- The backend runs at `http://localhost:8000`.

---

## Step 2: Install Mobile Dependencies (Expo SDK 54)

From the **Libaaz project root**:

```bash
cd mobile
npm install
npx expo install --fix
```

- `npx expo install --fix` ensures all packages match Expo SDK 54.
- Use **Node.js 20.19+** for SDK 54.

---

## Step 3: Start the Expo App

Still in the `mobile` folder:

```bash
npx expo start
```

A QR code and menu appear. Use **Expo Go** to open the app.

---

## Step 4: Open in Expo Go

| Target | Action |
|--------|--------|
| **Android Emulator** | Press `a`. Install **Expo Go** from Play Store in the emulator first. |
| **iOS Simulator** | Press `i` (Mac only). Expo Go runs in the simulator. |
| **Physical Device** | Install **Expo Go** from App Store / Play Store, then scan the QR code with the device camera. |
| **Web Browser** | Press `w` — opens at `http://localhost:8081` (no emulator needed). |

---

## Step 5: API URL for Emulator

The app auto-detects the API URL:

- **Android emulator**: `http://10.0.2.2:8000` (host localhost)
- **iOS Simulator**: `http://localhost:8000`
- **Physical device**: Set your Mac’s IP in `mobile/app.json` → `extra.apiUrl`, e.g. `"http://192.168.1.5:8000/api"`

---

## Troubleshooting

### Expo Go version mismatch

Ensure **Expo Go** matches SDK 54. Update Expo Go from the App Store / Play Store.

### "No apps connected" on Android

1. Install **Expo Go** in the emulator from Play Store.
2. Boot the emulator fully before pressing `a`.
3. Or use web: `npx expo start --web` and press `w`.

### Products or API not loading

1. Backend must be running: `http://localhost:8000/api/v1/products/` returns JSON.
2. Android emulator uses `http://10.0.2.2:8000` (set in `src/services/api.js`).

### Dependency / version warnings

```bash
cd mobile
npx expo install --fix
```

### Cache / Metro issues

```bash
cd mobile
rm -rf .expo node_modules/.cache
npx expo start --clear
```

### Full reinstall

```bash
cd mobile
rm -rf node_modules .expo package-lock.json
npm install
npx expo install --fix
npx expo start --clear
```

---

## Quick Commands (Copy & Paste)

**Terminal 1 (Django):**

```bash
cd /Users/4star/Desktop/Libaaz && source venv/bin/activate && python manage.py runserver 0.0.0.0:8000
```

**Terminal 2 (Expo):**

```bash
cd /Users/4star/Desktop/Libaaz/mobile && npm install && npx expo install --fix && npx expo start
```

Then press **`a`** (Android) or **`i`** (iOS Simulator) to open in **Expo Go**.

---

## Expo SDK 54 / Expo Go

- **Expo SDK 54** — React Native 0.81, React 19.1.0
- **Expo Go** — Run without building a native app; scan QR code to load the project.
- **Node.js** — 20.19+ required.
