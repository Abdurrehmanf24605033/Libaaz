# Libaaz Mobile App (React Native + Expo)

Mobile app for the Libaaz e-commerce site. Uses the same Django REST API as the web.

---

## What to install first

See **[INSTALL_FIRST.md](./INSTALL_FIRST.md)** for:

- Node.js
- Expo Go (on your phone)
- Optional: Watchman, Xcode (iOS), Android Studio (Android)

---

## How to run the app

**→ For a single, final step-by-step (including when Expo Go doesn’t open): see [RUN_APP_STEP_BY_STEP.md](./RUN_APP_STEP_BY_STEP.md).**

### 1. Start the Django backend

From the **Libaaz project root** (where `manage.py` is):

```bash
cd /Users/4star/Desktop/Libaaz
source venv/bin/activate   # or your venv
python manage.py runserver
```

Leave it running at **http://127.0.0.1:8000**.

### 2. Install dependencies and start Expo

Open a **new terminal**. Go to the mobile folder and start the app:

```bash
cd /Users/4star/Desktop/Libaaz/mobile
npm install
npx expo start
```

### 3. See the app on your phone

1. Install **Expo Go** on your phone (App Store / Google Play).
2. Make sure your phone and computer are on the **same Wi‑Fi**.
3. In the terminal (or in the browser that opened), you’ll see a **QR code**.
4. **iPhone:** Open the Camera app, point at the QR code, tap the banner → opens in Expo Go.
5. **Android:** Open Expo Go → “Scan QR code” → scan the code.

The app will load. If the API doesn’t respond (e.g. “Network request failed”), set the API URL to your computer’s IP (see below).

### 4. (Optional) Run on simulator

- **iOS (Mac only):** With Expo running, press **`i`** in the terminal (requires Xcode).
- **Android:** With Expo running, press **`a`** in the terminal (requires Android Studio and an emulator).

---

## API URL when using a real device

On a **real phone**, `http://127.0.0.1:8000` points to the phone itself, not your computer. So you need to use your **computer’s LAN IP** for the API.

1. Find your computer’s IP (e.g. **192.168.1.5**):
   - Mac: System Settings → Network → Wi‑Fi → Details, or run `ifconfig | grep "inet "` in the terminal.
   - Windows: `ipconfig` in Command Prompt.
2. Open **`mobile/src/config.js`** and set:
   ```js
   export const API_BASE = 'http://192.168.1.5:8000/api';  // use your IP
   ```
3. Restart the Expo app (shake device → Reload, or press `r` in the terminal).

**Android emulator:** use `http://10.0.2.2:8000/api` in `config.js`.  
**iOS simulator:** `http://127.0.0.1:8000/api` is fine.

---

## CORS (if the app can’t reach the API)

If you see “Network request failed” or CORS errors, allow the app to call your Django backend:

1. In **`libaaz/settings.py`** add to `INSTALLED_APPS`: `'corsheaders'`
2. Add to `MIDDLEWARE` (above `CommonMiddleware`): `'corsheaders.middleware.CorsMiddleware'`
3. Set:
   ```python
   CORS_ALLOWED_ORIGINS = [
       "http://localhost:19000",
       "http://localhost:19006",
       "http://127.0.0.1:19000",
       "http://127.0.0.1:19006",
   ]
   CORS_ALLOW_ALL_ORIGINS = True   # only for local dev; remove in production
   ```
   Or for a real device, add your Expo dev URL (e.g. `exp://192.168.1.5:8081`). Using `CORS_ALLOW_ALL_ORIGINS = True` in development is the quickest way to test.

---

## App features

- **Home:** Featured products
- **Shop:** Browse, search, filter by category
- **Product detail:** Image, price, add to cart, wishlist
- **Cart:** Update quantity, remove, proceed to checkout
- **Checkout:** Shipping details, place order (COD)
- **Account:** Sign in, register, my orders, sign out
- **Orders:** List and order detail

All data comes from your Django API at `http://127.0.0.1:8000/api` (or the URL in `src/config.js`).
