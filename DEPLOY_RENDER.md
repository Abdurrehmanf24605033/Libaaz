# Deploy Libaaz to Render (Free)

Follow these steps to get your Libaaz app live at `https://libaaz-xxxx.onrender.com`.

---

## 1. Push Code to GitHub

Ensure your code is on GitHub (you're using `Abdurrehmanf24605033/Libaaz`). Push the latest changes:

```bash
git add .
git commit -m "Add Render deployment config"
git push origin main
```

---

## 2. Deploy on Render (One-Click Blueprint)

1. Go to [dashboard.render.com](https://dashboard.render.com/)
2. Sign up or log in (GitHub login works)
3. Click **Blueprints** → **New Blueprint Instance**
4. Connect your **Libaaz** GitHub repo
5. Render will detect `render.yaml` and show the plan (web service + PostgreSQL)
6. Click **Apply**

Render will:
- Create a free PostgreSQL database
- Build and deploy your Django app
- Give you a URL like `https://libaaz-xxxx.onrender.com`

**First deploy takes 5–10 minutes.** The free web service sleeps after 15 min of inactivity; the first visit after that may take ~30 seconds to wake.

---

## 3. Add Environment Variables (Optional but Recommended)

In Render Dashboard → your **libaaz** service → **Environment**:

| Key | Value |
|-----|-------|
| `ALLOWED_HOSTS` | `libaaz-xxxx.onrender.com` (use your actual URL) |
| `STRIPE_PUBLIC_KEY` | Your Stripe live/test key |
| `STRIPE_SECRET_KEY` | Your Stripe live/test secret |
| `STRIPE_WEBHOOK_SECRET` | Webhook secret (after adding webhook in Stripe) |
| `EMAIL_HOST` | `smtp.gmail.com` |
| `EMAIL_PORT` | `587` |
| `EMAIL_HOST_USER` | Your Gmail |
| `EMAIL_HOST_PASSWORD` | Gmail app password |
| `CORS_ALLOWED_ORIGINS` | `https://your-mobile-app.com` (if using mobile API) |

`SECRET_KEY`, `DEBUG`, `DATABASE_URL` are already set by the blueprint. Re-deploy after changing env vars.

---

## 4. Create Admin User

1. In Render Dashboard → **libaaz** service → **Shell**
2. Run:
```bash
python manage.py createsuperuser
```
3. Enter username, email, password

---

## 5. Configure Stripe Webhook (for Payments)

1. Stripe Dashboard → Developers → Webhooks → Add endpoint
2. URL: `https://libaaz-xxxx.onrender.com/orders/stripe/webhook/`
3. Event: `payment_intent.succeeded`
4. Copy the webhook secret → add as `STRIPE_WEBHOOK_SECRET` in Render Environment

---

## 6. Media Files (Product Images)

On Render’s free tier, the filesystem is ephemeral—uploaded media will be lost on redeploy. For persistence:

- Use **AWS S3** or **Cloudflare R2** (see `.env-sample` for `AWS_*` vars)
- Or accept that product images reset on each deploy for now

---

## Your Live Link

After deployment, your app will be at:

**https://libaaz-xxxx.onrender.com**

(Replace `xxxx` with the ID Render assigns. Find it in the service URL.)

---

## Troubleshooting

- **500 error**: Check **Logs** in Render dashboard; often missing env vars or migration issues
- **Static files not loading**: WhiteNoise is configured; ensure `collectstatic` runs (in `build.sh`)
- **Database error**: Verify `DATABASE_URL` is linked (from blueprint); no manual setup needed
- **Slow first load**: Free services spin down after 15 min; first request wakes the server (~30 sec)
