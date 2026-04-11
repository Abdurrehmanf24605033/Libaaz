# How to Run Libaaz

## Django web app (main site)

From the **project root** (where `manage.py` is):

```bash
# First time: create venv, install deps, migrate
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env-sample .env       # then edit .env
python manage.py migrate
python manage.py runserver
```

Then open **http://localhost:8000**

See [README.md](README.md) for full setup (DB, env vars, superuser).

---

## Mobile app (Expo / React Native)

### One command that always works (opens in browser, no emulator)

From the **project root**:

```bash
cd mobile && npx expo start --web
```

The app opens in your browser. Use this if Android shows “No apps connected”.

### QR code + simulator

```bash
cd mobile && npx expo start
```

Then press `i` (iOS), `a` (Android — needs Expo Go in emulator), or `w` (browser).

If Expo gets stuck, see **[mobile/RUN_MOBILE.md](mobile/RUN_MOBILE.md)**.
