"""
Django settings for d1 project.
"""

from pathlib import Path
import os
import socket  # <-- moved to top for flake8
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

BOT_WEBHOOK_SECRETS = {
    "bot1": os.environ.get("BOT1_WEBHOOK_SECRET"),
    "bot2": os.environ.get("BOT2_WEBHOOK_SECRET"),
    "bot3": os.environ.get("BOT3_WEBHOOK_SECRET"),
    "bot4": os.environ.get("BOT4_WEBHOOK_SECRET"),
    "bot5": os.environ.get("BOT5_WEBHOOK_SECRET"),
}

# ---------------------------------------------------------
# Detect Docker build mode
# ---------------------------------------------------------
BUILDING_DOCKER = os.getenv("BUILDING_DOCKER", "0") == "1"

# ---------------------------------------------------------
# Security
# ---------------------------------------------------------
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "changeme-in-prod")
DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() == "true"

# Base allowed hosts from environment
ALLOWED_HOSTS = os.getenv("DJANGO_ALLOWED_HOSTS", "*").split(",")

# Always allow internal Docker hostnames
INTERNAL_ALLOWED = [
    "localhost",
    "127.0.0.1",
    "myapp",
    "myapp-blue",
    "myapp-green",
]

for host in INTERNAL_ALLOWED:
    if host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(host)

# ⭐ Dynamically allow this container's hostname
CURRENT_HOSTNAME = socket.gethostname()
if CURRENT_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(CURRENT_HOSTNAME)


# ---------------------------------------------------------
# TradingView Webhook Secret (Critical)
# ---------------------------------------------------------
TRADINGVIEW_WEBHOOK_SECRET = os.getenv("TRADINGVIEW_WEBHOOK_SECRET")

# PRODUCTION: enforce required secret
if not DEBUG and not BUILDING_DOCKER and not TRADINGVIEW_WEBHOOK_SECRET:
    raise RuntimeError(
        "Missing TRADINGVIEW_WEBHOOK_SECRET — required in production for secure trading webhooks."
    )

# DEBUG or Docker build: warn if missing, but do not block
if (DEBUG or BUILDING_DOCKER) and not TRADINGVIEW_WEBHOOK_SECRET:
    print(
        "WARNING: TRADINGVIEW_WEBHOOK_SECRET is missing (allowed during DEBUG/BUILD mode)"
    )

# ---------------------------------------------------------
# Installed Apps
# ---------------------------------------------------------
INSTALLED_APPS = [
    "django_prometheus",  # must be first
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "d1.tradingbot",
]

# ---------------------------------------------------------
# Middleware
# ---------------------------------------------------------
MIDDLEWARE = [
    "django_prometheus.middleware.PrometheusBeforeMiddleware",
    "django.middleware.security.SecurityMiddleware",
    # Prod vs Debug middleware sets
    *(
        [
            "django.middleware.common.CommonMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.contrib.sessions.middleware.SessionMiddleware",
            "django.contrib.auth.middleware.AuthenticationMiddleware",
            "django.contrib.messages.middleware.MessageMiddleware",
            "django.middleware.clickjacking.XFrameOptionsMiddleware",
        ]
    ),
    "django_prometheus.middleware.PrometheusAfterMiddleware",
]

ROOT_URLCONF = "d1.urls"

# ---------------------------------------------------------
# Templates
# ---------------------------------------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "d1.wsgi.application"

# ---------------------------------------------------------
# Database
# ---------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django_prometheus.db.backends.postgresql",
        "NAME": os.getenv("POSTGRES_DB", "myappdb"),
        "USER": os.getenv("POSTGRES_USER", "botadmin"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", "supersecret"),
        "HOST": os.getenv("POSTGRES_HOST", "postgres"),
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
    }
}

# ---------------------------------------------------------
# Password Validation
# ---------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------
# Localization
# ---------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "America/Chicago"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------
# Static / Media
# ---------------------------------------------------------
STATIC_URL = "/static/"
MEDIA_URL = "/media/"

STATIC_ROOT = "/app/static/"
MEDIA_ROOT = BASE_DIR / "media"

STATICFILES_DIRS = []

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ----------------------------------------
# LOGGING CONFIG (Structured JSON for Loki)
# ----------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "format": '{"time": "%(asctime)s", "level": "%(levelname)s", '
            '"logger": "%(name)s", "message": "%(message)s"}'
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json",
        }
    },
    "loggers": {
        "django": {"handlers": ["console"], "level": "INFO"},
        "trading": {"handlers": ["console"], "level": "INFO"},
    },
}
