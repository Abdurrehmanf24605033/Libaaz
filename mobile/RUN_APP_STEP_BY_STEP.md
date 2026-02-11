# Run Libaaz mobile app – final step-by-step

Follow these steps **in order**. Use a terminal (VS Code or system).

---

## Recommended: Android emulator (app loads quickly, like before)

Use this so the emulator connects to Metro and the Libaaz app loads without hanging:

1. **Start the emulator first**  
   Android Studio → **Device Manager** → click **Play** next to **Medium_Phone_API_36.1** (or your device). Wait until the home screen appears.

2. **Start Metro for the emulator** (in the `mobile` folder):
   ```bash
   npm run start:android-emu
   ```
   This runs `adb reverse` so the emulator can reach Metro, and starts Metro with `127.0.0.1` so the app loads quickly.

3. When you see **Metro waiting on...** and the QR code, press **a** to open on Android.  
   Expo Go (or your dev build) will open **exp://127.0.0.1:8081** and the app should load.

If you already use a **development build** (you ran `npx expo run:android` before), start the emulator, run `npm run start:android-emu`, then open the **Libaaz** app from the emulator’s app drawer — it will connect to Metro and load.

---

## "adb: device 'emulator-5554' not found" / "List of devices attached" (empty)

**Cause:** No Android emulator or phone is connected. Start the emulator **before** pressing **a** or running the app.

**Fix:**
1. Open **Android Studio** → **Device Manager** (or **More Actions** → **Virtual Devices**).
2. Click the **Play** (▶) button next to your device (e.g. Medium_Phone_API_36.1).
3. Wait until the emulator is fully booted (home screen visible).
4. In a terminal run: `adb devices` — you should see `emulator-5554   device`.
5. Then in the `mobile` folder run `npx expo start` and press **a**, or run `npx expo run:android` to build and open the app.

---

## FetchError: api.expo.dev ... read ECONNRESET (Metro won't start)

**Cause:** Your network (or firewall/VPN) is blocking or resetting the connection to Expo's server.

**Fix (try in order):**
1. **Offline mode** (skips the request): run `npm run start:offline` in the `mobile` folder. If Metro starts, press **a** after the emulator is running.
2. **Different network** — Try another Wi‑Fi or temporarily disable VPN.
3. **Retry** — Sometimes the request works on a second try: `npx expo start`.

---

## If you see "No apps connected" / app not loading

Expo says "No apps connected" when the phone or emulator can’t reach Metro. Try these in order:

1. **Tunnel mode (often fixes it)**  
   In the `mobile` folder run:
   ```bash
   npm run start:tunnel
   ```
   Wait until it shows a **tunnel URL** (e.g. `exp://xxx.ngrok.io`). Then on the emulator/phone open Expo Go and enter that URL, or scan the new QR code. Tunnel works even when LAN doesn’t.

2. **Android emulator: port reverse**  
   So the emulator can reach Metro on your Mac:
   ```bash
   adb reverse tcp:8081 tcp:8081
   ```
   Then in Expo Go on the emulator try: `exp://127.0.0.1:8081` (or the URL Expo printed). Start Metro with `npm start` in another terminal first.

3. **Use a development build instead of Expo Go**  
   Build and run the app on the emulator so it connects to Metro without Expo Go:
   ```bash
   cd mobile
   npx expo run:android
   ```
   After the first build, next time you can start the emulator and run `npm start`, then open the **Libaaz** app (not Expo Go) on the emulator.

4. **Order of steps**  
   Start **Metro first** (`npm start` or `npm run start:tunnel`), wait until it says "Metro waiting on...". Then start the emulator (or open Expo Go on device) and open the app/URL. Press **a** in the Metro terminal to open on Android after the emulator is running.

---

## If you see the red error and no app pages (use this)

Expo Go often shows a **red error** (e.g. “PlatformConstants could not be found”) and the real app screens never appear. The fix is to **run a development build** so the app uses its own native binary instead of Expo Go.

### Option 1: Android emulator (recommended)

**For a click-by-click Android Studio setup and where to run each terminal command, see the section [Android Studio + ANDROID_HOME – step by step](#android-studio--android_home--step-by-step-every-click) below.**

1. **Install Android Studio** (if you don’t have it): [developer.android.com/studio](https://developer.android.com/studio) → download and install. Open it once and complete the setup wizard so it installs the **Android SDK** (default location: `~/Library/Android/sdk`).

2. **Set ANDROID_HOME** so the terminal can find the SDK and `adb`:
   - Open your shell config (for zsh: `nano ~/.zshrc`; for bash: `nano ~/.bash_profile`).
   - Add these lines at the end (use your actual SDK path if different; Android Studio usually uses the first one):
     ```bash
     export ANDROID_HOME=$HOME/Library/Android/sdk
     export PATH=$PATH:$ANDROID_HOME/platform-tools
     export PATH=$PATH:$ANDROID_HOME/emulator
     export PATH=$PATH:$ANDROID_HOME/tools
     export PATH=$PATH:$ANDROID_HOME/tools/bin
     ```
   - Save (Ctrl+O, Enter, Ctrl+X in nano), then run: `source ~/.zshrc` (or `source ~/.bash_profile`).
   - Check: `echo $ANDROID_HOME` should print `/Users/4star/Library/Android/sdk`, and `adb version` should run without "ENOENT".  
   - **If the folder doesn’t exist yet:** Install Android Studio, open it → **More Actions** or **Configure** → **SDK Manager** → ensure **Android SDK** is installed and note the **Android SDK location** (e.g. `~/Library/Android/sdk`). Use that path in `ANDROID_HOME`.

3. **Create an emulator:** Open Android Studio → **Device Manager** (or More Actions → Virtual Device Manager) → **Create Device** → pick a phone (e.g. Pixel 6) → **Next** → download a **system image** (e.g. API 34) → **Next** → **Finish**.
4. **Start the emulator:** In Device Manager, click the **Play** button next to your device.
5. **Install dependencies and run the app** (first time will build native code; can take several minutes):

   ```bash
   cd /Users/4star/Desktop/Libaaz/mobile
   npm install
   npx expo run:android
   ```

   When the build finishes, the **Libaaz app will open in the emulator** and you should see the real app (Home, Shop, Cart, etc.), not the red screen.

6. **Start the backend** so the app can load data (in another terminal):

   ```bash
   cd /Users/4star/Desktop/Libaaz
   source venv/bin/activate
   python manage.py runserver
   ```

   For the **emulator**, the app must call your Mac. In `mobile/src/config.js` set:  
   `export const API_BASE = 'http://10.0.2.2:8000/api';`  
   (On Android emulator, `10.0.2.2` is the host machine.)

7. **Next times:** To run the app again, start the emulator, then in `mobile/` run:

   ```bash
   npx expo start
   ```
   The already-installed Libaaz app on the emulator will connect to Metro; you don’t need to scan a QR code or use Expo Go.

### Option 2: Physical Android phone (no Expo Go)

1. On your phone: **Settings → About phone** → tap **Build number** 7 times to enable Developer options. Then **Settings → Developer options** → turn on **USB debugging**.
2. Connect the phone to your Mac with a USB cable.
3. In terminal:

   ```bash
   cd /Users/4star/Desktop/Libaaz/mobile
   npm install
   npx expo run:android --device
   ```

   Pick your phone if asked. The first build can take several minutes. When it finishes, the **Libaaz app is installed on your phone** and opens; use it like a normal app (no Expo Go).

4. For the API from the phone, set your Mac’s IP in `mobile/src/config.js`:  
   `export const API_BASE = 'http://YOUR_MAC_IP:8000/api';`  
   (Find Mac IP: System Settings → Network → Wi‑Fi → Details, or `ifconfig | grep "inet "`.)

---

## Android Studio + ANDROID_HOME – step by step (every click)

**Where to run commands:**
- **"In terminal"** = any terminal (VS Code terminal, or macOS Terminal / iTerm). You can be in any directory unless we say "in `mobile`" or "in Django root".
- **"In `mobile`"** = first run `cd /Users/4star/Desktop/Libaaz/mobile`, then run the command.
- **"In Django root"** = first run `cd /Users/4star/Desktop/Libaaz`, then run the command.

### Step 1: Install Android Studio (if you don't have it)

1. In a **browser**, go to: **https://developer.android.com/studio**
2. Click the big green button: **"Download Android Studio"**.
3. Open the downloaded **.dmg** file (e.g. from Downloads).
4. In the window that opens: **drag the "Android Studio" icon** into the **"Applications"** folder.
5. Eject the disk (right‑click → Eject) and close the window.
6. Open **Android Studio** from **Applications** (or Spotlight: Cmd+Space, type "Android Studio", Enter).

**First-time setup wizard (do this so the SDK is installed):**

7. If it says **"Import Android Studio Settings from…"** → choose **"Do not import settings"** → click **OK**.
8. Click **"Next"** on the Welcome screen.
9. Choose **"Standard"** install → click **"Next"**.
10. Pick a **UI theme** (Light or Dark) → click **"Next"**.
11. It will show **"Verify Settings"** (SDK path, etc.). Note the **Android SDK Location** (usually `~/Library/Android/sdk` = `/Users/4star/Library/Android/sdk`). Click **"Next"**.
12. Wait for **"Downloading Components"** to finish (SDK, platform-tools, etc.) → then click **"Finish"**.
13. You can then **"Start a new project"** or **"Close"** the project wizard. The SDK is now installed.

**If your SDK is somewhere else:**  
- In Android Studio menu bar: **Android Studio** → **Settings** (or **Preferences** on Mac).  
- Left sidebar: **Languages & Frameworks** → **Android SDK**.  
- At the top you'll see **"Android SDK location"** (e.g. `/Users/4star/Library/Android/sdk`). Use that exact path in Step 2.

### Step 2: Set ANDROID_HOME in the terminal

All commands below are run in **any terminal** (you can be in any directory).

1. **Open your zsh config in the terminal:**
   ```bash
   nano ~/.zshrc
   ```
   (If you use bash instead of zsh, use: `nano ~/.bash_profile`.)

2. **Go to the end of the file:**  
   Use the **arrow keys** to move the cursor to the very last line (after any existing text).

3. **Paste these lines** (they set ANDROID_HOME and add SDK tools to PATH):
   ```bash
   export ANDROID_HOME=$HOME/Library/Android/sdk
   export PATH=$PATH:$ANDROID_HOME/platform-tools
   export PATH=$PATH:$ANDROID_HOME/emulator
   export PATH=$PATH:$ANDROID_HOME/tools
   export PATH=$PATH:$ANDROID_HOME/tools/bin
   ```
   - If your SDK is in a different folder (from Android Studio → Settings → Android SDK), replace `$HOME/Library/Android/sdk` with that path.

4. **Save and exit in nano:**  
   - Press **Ctrl+O** (to save).  
   - Press **Enter** (to confirm the filename).  
   - Press **Ctrl+X** (to exit).

5. **Reload your config** (in the same terminal or a new one):
   ```bash
   source ~/.zshrc
   ```
   (If you used bash: `source ~/.bash_profile`.)

6. **Check that ANDROID_HOME is set:**
   ```bash
   echo $ANDROID_HOME
   ```
   You should see: **`/Users/4star/Library/Android/sdk`** (or your SDK path).  
   If you see nothing, the path in Step 3 might be wrong; use the path from Android Studio → Settings → Android SDK.

7. **Check that `adb` works:**
   ```bash
   adb version
   ```
   You should see the **ADB version** (e.g. "Android Debug Bridge version 1.0.41").  
   If you see **"command not found"** or **"ENOENT"**, ANDROID_HOME or PATH is wrong; fix the path in `~/.zshrc` and run `source ~/.zshrc` again.

### Step 3: Create an Android emulator (in Android Studio)

1. Open **Android Studio**.
2. On the welcome screen, click **"More Actions"** (or **"Configure"**) → **"Virtual Device Manager"** (or **"Device Manager"**).
3. Click **"Create Device"** (or the **+** button).
4. **Select Hardware:** e.g. **"Pixel 6"** → click **"Next"**.
5. **System Image:** choose a **Release** (e.g. **"UpsideDownCake"** or **API 34**). If it says **"Download"** next to it, click **"Download"** → wait → then **"Next"**.
6. Click **"Next"** on the AVD configuration screen, then **"Finish"**.  
   Your new virtual device appears in the list.

### Step 4: Start the emulator

1. In **Device Manager**, find your device (e.g. Pixel 6).
2. Click the **Play** (▶) button next to it.  
   The emulator window will open and boot (wait until you see the home screen).

### Step 4b: If the emulator "quits before opening" (Expo error)

If `npx expo run:android` says the emulator quit before opening:

1. **Start the emulator manually first** (in any terminal):
   ```bash
   $ANDROID_HOME/emulator/emulator -list-avds
   ```
   Note the AVD name (e.g. `Medium_Phone_API_36.1`). Then:
   ```bash
   $ANDROID_HOME/emulator/emulator @Medium_Phone_API_36.1
   ```
   Leave this terminal open and **wait until the emulator window shows the Android home screen** (can take 1–2 minutes).

2. **Then** in another terminal run the app (Expo will use the already-running emulator):
   ```bash
   cd /Users/4star/Desktop/Libaaz/mobile
   npx expo run:android
   ```

3. **If the emulator still crashes:** Open **Android Studio** → **Device Manager** → click the **Play** (▶) button next to your device and see if it starts from there. If it does, once the home screen is visible run `npx expo run:android` in the mobile folder.

4. **Other options:** Create a new AVD (e.g. Pixel 6, API 34) in Device Manager and use that; or use a **physical Android phone** with USB debugging and run: `npx expo run:android --device`.

### Step 4c: If you see "adb: device offline" or "Failed to get properties... device offline"

The emulator window may be open but ADB sees the device as offline (often after "Failed to load snapshot 'default_boot'").

1. **Close the emulator** (close the emulator window or stop the process in the terminal where you started it).

2. **Reset ADB** (in any terminal):
   ```bash
   adb kill-server
   adb start-server
   ```

3. **Start the emulator without loading the broken snapshot** (full boot):
   ```bash
   $ANDROID_HOME/emulator/emulator @Medium_Phone_API_36.1 -no-snapshot-load
   ```
   Leave this running. Wait **2–3 minutes** until the **Android home screen** is fully visible and you can tap it (first boot can be slow).

4. **Check that ADB sees the device as "device" (not "offline")**:
   ```bash
   adb devices
   ```
   You want a line like: `emulator-5554   device`. If it says `offline`, wait a bit and run `adb devices` again until it shows `device`.

5. **Then** in another terminal run the app:
   ```bash
   cd /Users/4star/Desktop/Libaaz/mobile
   npx expo run:android
   ```

6. **If it stays offline:** In Android Studio → **Device Manager** → click the **▼** next to your AVD → **Cold Boot Now**. When the emulator finishes booting, run `adb devices` then `npx expo run:android`. Or create a **new AVD** (e.g. Pixel 6, API 34) and use that.

### Step 5: Run the Libaaz app on the emulator

**Where:** These commands are run from the **mobile** folder (Libaaz React Native app), **not** the Django folder.

1. In terminal, go to the mobile project:
   ```bash
   cd /Users/4star/Desktop/Libaaz/mobile
   ```
2. Install dependencies (if you haven't already):
   ```bash
   npm install
   ```
3. Build and run the Android app (first time can take several minutes):
   ```bash
   npx expo run:android
   ```
   When the build finishes, the **Libaaz app** will open in the emulator (Home, Shop, Cart, etc.).

### Step 6: Start the Django backend (so the app can load data)

**Where:** This is run from the **Django project root** (where `manage.py` is), in a **second terminal**.

1. Open a **new terminal** (leave the one in `mobile` running if Metro is still needed).
2. Go to the Django project and activate the virtualenv:
   ```bash
   cd /Users/4star/Desktop/Libaaz
   source venv/bin/activate
   ```
3. Start the server:
   ```bash
   python manage.py runserver
   ```
   You should see: `Starting development server at http://127.0.0.1:8000/`.

**Emulator API URL:** In `mobile/src/config.js` set:
```js
export const API_BASE = 'http://10.0.2.2:8000/api';
```
(On the Android emulator, `10.0.2.2` is your Mac.)

### Quick reference: where each command runs

| What you're doing              | Directory      | Command |
|--------------------------------|----------------|--------|
| Edit shell config              | Any            | `nano ~/.zshrc` |
| Reload config / check adb      | Any            | `source ~/.zshrc`, `echo $ANDROID_HOME`, `adb version` |
| Install deps for mobile app    | **mobile**     | `cd /Users/4star/Desktop/Libaaz/mobile` then `npm install` |
| Run Android app / build        | **mobile**     | `cd /Users/4star/Desktop/Libaaz/mobile` then `npx expo run:android` |
| Start Django backend           | **Django root**| `cd /Users/4star/Desktop/Libaaz` then `source venv/bin/activate` then `python manage.py runserver` |

---

## Step 1: Prerequisites on your computer

- **Node.js** installed. Check: `node -v` (v18+). If missing: [nodejs.org](https://nodejs.org) LTS or `brew install node`.
- **Java (JDK 17)** for the Android build. The Android/Expo build requires **Java 17** (Java 21 is not enough). If you see "Cannot find a Java installation... matching: {languageVersion=17}":
  - **Option A – Homebrew:** Fix permissions if needed (`sudo chown -R $(whoami) /usr/local/Cellar /usr/local/Homebrew ...` as Homebrew suggests), then run:
    ```bash
    brew install openjdk@17
    export JAVA_HOME=$(/usr/libexec/java_home -v 17)
    ```
    Add that `export` line to `~/.zshrc` so it persists. Then run `source ~/.zshrc` and `npx expo run:android` again.
  - **Option B – Manual install:** Download JDK 17 (e.g. [Adoptium Temurin 17](https://adoptium.net/temurin/releases/?version=17&os=mac&arch=x64&package=jdk)), install the .pkg or unpack the .tar.gz to a folder (e.g. `~/jdk17`). Then in `~/.zshrc` set:
    ```bash
    export JAVA_HOME=$HOME/jdk17
    ```
    (or the path where you unpacked it, e.g. `/Library/Java/JavaVirtualMachines/temurin-17.jdk/Contents/Home`). Run `source ~/.zshrc` and `npx expo run:android` again.
- **Dependencies** in the mobile folder. In terminal run:

```bash
cd /Users/4star/Desktop/Libaaz/mobile
npm install
```

If that fails, run: `npm install --legacy-peer-deps` then continue.

---

## Step 2: Start the Django backend

In a **first terminal**:

```bash
cd /Users/4star/Desktop/Libaaz
source venv/bin/activate
python manage.py runserver
```

Leave it running. You should see something like: `Starting development server at http://127.0.0.1:8000/`.

---

## Step 3: Start Expo (with cache clear)

Open a **second terminal**:

```bash
cd /Users/4star/Desktop/Libaaz/mobile
npx expo start -c
```

Wait until you see:
- **“Metro waiting on exp://…”**
- A **QR code** in the terminal (and often in the browser tab that opened).

Leave this terminal running.

---

## Step 4: Phone setup (for Expo Go)

1. **Install or update Expo Go** on your phone:
   - **Android:** Google Play → search **“Expo Go”** → Install or **Update**.
   - **iPhone:** App Store → **Expo Go** → Install or **Update**.
2. **Same Wi‑Fi:** Connect your **phone and Mac** to the **same Wi‑Fi network** (not mobile data).

---

## Step 5: Open the app on your phone

**Option A – Scan the QR code (recommended)**

- **Android:** Open the **Expo Go** app → tap **“Scan QR code”** → point the camera at the **QR code in the terminal or browser**.
- **iPhone:** Open the **Camera** app → point at the QR code → tap the banner that appears → it will open in Expo Go.

**Option B – If the app doesn’t load or Expo Go “doesn’t open it” (connection issues)**

Use **tunnel** mode so the phone can reach your computer even on strict Wi‑Fi:

1. Stop Expo (Ctrl+C in the Expo terminal).
2. Start with tunnel:
   ```bash
   cd /Users/4star/Desktop/Libaaz/mobile
   npx expo start -c --tunnel
   ```
3. When it says “Tunnel ready” and shows a new QR code, **scan that QR code** with Expo Go.

The first time you use `--tunnel`, it may ask to install `@expo/ngrok`; type `y` and press Enter.

---

## Step 6: If the app loads but can’t reach the API (e.g. “Network request failed”)

On a **real phone**, `127.0.0.1` is the phone itself, not your Mac. Use your **computer’s IP**:

1. **Find your Mac’s IP:** System Settings → Network → Wi‑Fi → Details, or in terminal: `ifconfig | grep "inet "` (look for something like `192.168.0.120` or `192.168.1.x`).
2. **Edit** `mobile/src/config.js` and set:
   ```js
   export const API_BASE = 'http://YOUR_MAC_IP:8000/api';
   ```
   Example: `http://192.168.0.120:8000/api`.
3. In the Expo terminal press **`r`** to reload the app (or shake the device → Reload).

---

## Step 7: If Expo Go shows the red error and no app pages

**Use the development build** at the top of this doc: **“If you see the red error and no app pages”**. That installs the real app (emulator or phone) so you see the actual screens instead of the red error. Don’t rely on Expo Go for this project if you keep seeing the red screen.

---

## Quick reference

| Goal              | Command / action |
|-------------------|------------------|
| Install deps      | `cd mobile` → `npm install` (or `npm install --legacy-peer-deps`) |
| Start backend     | `cd Libaaz` → `source venv/bin/activate` → `python manage.py runserver` |
| Start Expo        | `cd mobile` → `npx expo start -c` |
| Start Expo tunnel | `cd mobile` → `npx expo start -c --tunnel` |
| Reload app        | Press **`r`** in Expo terminal, or shake device → Reload |
| Open on emulator  | Press **`a`** (Android) or **`i`** (iOS) in Expo terminal |

---

## Summary

1. `npm install` in `mobile/`.
2. Start Django in one terminal; start Expo with `npx expo start -c` in another.
3. Update Expo Go on the phone; use same Wi‑Fi; scan the QR code with Expo Go (or Camera on iPhone).
4. If connection fails, try `npx expo start -c --tunnel` and scan the new QR code.
5. If Expo Go still doesn’t open the app, use the Android emulator and press **`a`** in the Expo terminal.
