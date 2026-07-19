"""
Django settings for Libaaz project (libaaz/settings.py).

WHAT THIS FILE DOES:
  Central configuration: database, installed apps, security, static files,
  email, Stripe, API (JWT, CORS). Django loads this when the app runs.

CONCEPTS:
  - config() from python-decouple: reads from .env file (or environment variables)
    so we don't put secrets (SECRET_KEY, passwords) in code.
  - BASE_DIR: the project root folder (parent of the folder containing settings.py).
"""
from pathlib import Path
from decouple import config  # Read .env variables: config('SECRET_KEY')
import os
import dj_database_url  # Parse DATABASE_URL (used on Render/Railway) into Django DB config

# BASE_DIR = path to project root (folder that contains manage.py).
# __file__ = this file (settings.py). .parent = libaaz/, .parent.parent = project root.
BASE_DIR = Path(__file__).resolve().parent.parent



# ---------- SECURITY ----------
# SECRET_KEY: used to sign sessions/cookies; must be random and secret in production.
SECRET_KEY = config('SECRET_KEY', default='unsafe-secret-key-for-dev')
# DEBUG: True = show detailed errors; must be False in production.
DEBUG = config('DEBUG', default=True, cast=bool)
DJANGO_ENV = config('DJANGO_ENV', default='development', cast=str)

# ALLOWED_HOSTS: list of hostnames this site can serve (security). Comma-separated in .env.
_allowed_hosts_raw = config("ALLOWED_HOSTS", default="", cast=str)
ALLOWED_HOSTS = [s.strip() for s in _allowed_hosts_raw.split(",") if s.strip()]

# Optional: for checkout address picker (Google Maps / Places)
GOOGLE_MAPS_API_KEY = config("GOOGLE_MAPS_API_KEY", default="", cast=str)

# Safe dev defaults even if ALLOWED_HOSTS is empty
if DEBUG:
    for _h in ("localhost", "127.0.0.1", "[::1]", "testserver", "10.0.2.2", "192.168.0.101"):
        if _h not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(_h)
# Render.com: allow RENDER_EXTERNAL_HOSTNAME or *.onrender.com
_render_host = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
if _render_host and _render_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(_render_host)
elif config('DATABASE_URL', default='') and '.onrender.com' not in ','.join(ALLOWED_HOSTS):
    ALLOWED_HOSTS.append('.onrender.com')

# Railway.app: allow RAILWAY_STATIC_URL or *.up.railway.app
_railway_host = os.environ.get('RAILWAY_STATIC_URL')
if _railway_host:
    _railway_host_clean = _railway_host.replace('https://', '').replace('http://', '').split('/')[0]
    if _railway_host_clean not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_railway_host_clean)
if '.up.railway.app' not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append('.up.railway.app')


# ---------- APPLICATION DEFINITION ----------
# Every Django app (our code + Django's + third-party) must be listed here.
INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # local apps
    'category',
    'accounts',
    'store',
    'carts',
    'orders',
    'core',
    'dashboard',
    'api',
    'payments',

    # third-party
    'corsheaders',
    'rest_framework',
    'storages',
]

# MIDDLEWARE: code that runs on EVERY request (order matters). Security → Session → CORS → etc.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Serves static files in production
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'libaaz.middleware.CacheHeadersMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Session timeout only applies to logged-in admin/users; kept long so browsing is uninterrupted
SESSION_COOKIE_AGE = 86400  # 24 hours

# CORS: allow mobile app (Expo) and other clients to call the API
_cors_origins = config("CORS_ALLOWED_ORIGINS", default="", cast=str)
CORS_ALLOWED_ORIGINS = [s.strip() for s in _cors_origins.split(",") if s.strip()]
CORS_ALLOW_ALL_ORIGINS = DEBUG and not CORS_ALLOWED_ORIGINS  # dev: allow all if not set

ROOT_URLCONF = 'libaaz.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'category.context_processors.menu_links',
                'carts.context_processors.counter',
                'store.context_processors.wishlist_counter',
                'store.context_processors.compare_counter',
                'core.context_processors.store_map',
                'libaaz.context_processors.sellify_search',
            ],
        },
    },
]

WSGI_APPLICATION = 'libaaz.wsgi.application'


# We use a custom user model (accounts.Account), not Django's default User.
AUTH_USER_MODEL = 'accounts.Account'


# ---------- DATABASE ----------
# Priority: 1) DATABASE_URL (Render/Railway), 2) RDS_* env vars, 3) SQLite for local dev.
_db_url = os.environ.get('DATABASE_URL') or config('DATABASE_URL', default='')
if _db_url:
    DATABASES = {'default': dj_database_url.config(default=_db_url, conn_max_age=600)}
elif 'RDS_DB_NAME' in os.environ:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ['RDS_DB_NAME'],
            'USER': os.environ['RDS_USERNAME'],
            'PASSWORD': os.environ['RDS_PASSWORD'],
            'HOST': os.environ['RDS_HOSTNAME'],
            'PORT': os.environ['RDS_PORT'],
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }


# PASSWORD VALIDATION
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# INTERNATIONALIZATION
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_L10N = True
USE_TZ = True


# STATIC & MEDIA FILES (LOCAL SAFE)
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'libaaz/static',
    BASE_DIR / 'static',
]
STATIC_ROOT = BASE_DIR / 'staticfiles'

# WhiteNoise: compressed static files in production
if not DEBUG:
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'


# AWS (SAFE DEFAULTS — WILL NOT CRASH)
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID', default='')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY', default='')
AWS_STORAGE_BUCKET_NAME = config('AWS_STORAGE_BUCKET_NAME', default='')


# MESSAGE TAGS
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.ERROR: 'danger',
}


# EMAIL (SAFE DEFAULTS)
EMAIL_HOST = config('EMAIL_HOST', default='')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='noreply@libaaz.com')


# STRIPE PAYMENT (Sprint 5)
STRIPE_PUBLIC_KEY = config('STRIPE_PUBLIC_KEY', default='')
STRIPE_SECRET_KEY = config('STRIPE_SECRET_KEY', default='')
STRIPE_WEBHOOK_SECRET = config('STRIPE_WEBHOOK_SECRET', default='')


# DRF / AUTH (Sprint 1) — API-first config
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.AllowAny",
    ),
    "DEFAULT_RENDERER_CLASSES": (
        "rest_framework.renderers.JSONRenderer",
    ),
    "EXCEPTION_HANDLER": "api.core.exceptions.api_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": (
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ),
    "DEFAULT_THROTTLE_RATES": {
        "anon": "1000/hour",
        "user": "5000/hour",
    },
}

# JWT token lifetimes
from datetime import timedelta
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
# SECURITY SETTINGS (Sprint 9)
if not DEBUG:
    SECURE_SSL_REDIRECT = False
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# CACHING – admin dashboard stats/charts cached to avoid hanging on slow queries.
# LocMemCache: works immediately, no setup. For production multi-worker, use DatabaseCache
# (run: python manage.py createcachetable) or Redis for shared cache.
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'libaaz-dashboard',
        'OPTIONS': {'MAX_ENTRIES': 1000},
    }
}

# RATE LIMITING (Sprint 9)
RATELIMIT_ENABLE = True
RATELIMIT_USE_CACHE = 'default'