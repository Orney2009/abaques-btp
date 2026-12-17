"""
Django settings for the Abaques BTP project.

See docs/Abaques-BTP-docs/DTS_Abaques-BTP_2026-09-10.md (sections 3, 4, 10)
for the rationale behind the choices below.
"""

from datetime import timedelta
from pathlib import Path

import dj_database_url
import sentry_sdk
from decouple import Csv, config
from sentry_sdk.integrations.django import DjangoIntegration

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", default=False, cast=bool)
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="", cast=Csv())


# Application definition

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "django_filters",
    "django_jsonform",
    "core",
    "comptes",
    "catalogue",
    "calcul",
    "historique",
    "signalements",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Database
# https://docs.djangoproject.com/en/stable/ref/settings/#databases
# DATABASE_URL, ex. dev : postgres://user:password@localhost:5432/abaques_btp

DATABASES = {
    "default": dj_database_url.parse(
        config("DATABASE_URL", default="sqlite:///" + str(BASE_DIR / "db.sqlite3")),
        conn_max_age=600,
    )
}


# Password validation
# https://docs.djangoproject.com/en/stable/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Internationalization
# https://docs.djangoproject.com/en/stable/topics/i18n/

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/stable/howto/static-files/

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "comptes.Utilisateur"


# Django REST Framework
# https://www.django-rest-framework.org/api-guide/settings/

# AB-004 : seul usage du cache, les compteurs de throttling. En base pour que
# les workers gunicorn partagent le même quota et qu'il survive à l'arrêt
# automatique de la machine Fly. Table créée par `createcachetable`.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "cache_compteurs",
    }
}

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticatedOrReadOnly",),
    "DEFAULT_FILTER_BACKENDS": ("django_filters.rest_framework.DjangoFilterBackend",),
    "EXCEPTION_HANDLER": "core.exceptions.gestionnaire_exceptions",
    # Pas de pagination globale (DTS section 6.1) — seul /historique/ est
    # paginé, via une pagination_class définie sur sa vue (L04).
    # Pas de DEFAULT_THROTTLE_CLASSES global (DTS section 6.1), uniquement des
    # scopes nommés : anti brute-force sur /auth/token/, anti-spam sur le POST
    # public de /signalements/ (AB-003).
    # Fly.io : fly-proxy ajoute l'IP réelle du client en dernier dans
    # X-Forwarded-For. Sans NUM_PROXIES, DRF identifie le client par l'en-tête
    # entier, qu'il peut forger pour échapper au throttling. Sans en-tête (dev
    # local), DRF retombe sur REMOTE_ADDR.
    "NUM_PROXIES": 1,
    "DEFAULT_THROTTLE_RATES": {
        "auth-token": "5/min",
        "signalement-creation": "5/hour",
    },
}

# djangorestframework-simplejwt
# https://django-rest-framework-simplejwt.readthedocs.io/
# Access/refresh token lifetimes : valeurs par défaut raisonnables pour une
# SPA découplée sans "remember me" dédié (DTS section 4.1) ; à revisiter si
# le besoin s'en fait sentir en usage réel.

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": False,
}

# django-cors-headers — autorise les appels cross-origin depuis la SPA Vue
# (DTS section 3.2)

CORS_ALLOWED_ORIGINS = config("CORS_ALLOWED_ORIGINS", default="", cast=Csv())

# Sentry — capture des erreurs backend (DTS section 8.1). Best effort : une
# indisponibilité de Sentry ne doit jamais bloquer l'application.

SENTRY_DSN = config("SENTRY_DSN", default="")
if SENTRY_DSN:
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[DjangoIntegration()],
        environment=config("ENVIRONMENT", default="development"),
        send_default_pii=False,
        traces_sample_rate=0.0,
    )
