"""Production settings — HTTPS, PostgreSQL, WhiteNoise, optional Cloudinary / Sentry.

Required environment variables on the host (e.g. Render):
    SECRET_KEY, DATABASE_URL
Optional:
    ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS, CLOUDINARY_URL, SENTRY_DSN, DEBUG,
    SECURE_SSL_REDIRECT, POPULATE_SECRET, EMAIL_HOST / EMAIL_PORT / EMAIL_HOST_USER / EMAIL_HOST_PASSWORD
"""
import logging
import os

import dj_database_url

from .base import *  # noqa: F401,F403
from .base import (  # noqa: F401
    DEBUG, INSTALLED_APPS, MIDDLEWARE, SECRET_KEY, STORAGES, _INSECURE_DEV_KEY, env_get,
)

# ─── Hosts / CSRF ─────────────────────────────────────────────────────────────
_render_host = os.environ.get('RENDER_EXTERNAL_HOSTNAME', '')
ALLOWED_HOSTS = env_get('ALLOWED_HOSTS', '.onrender.com,localhost,127.0.0.1', cast=list)
if _render_host and _render_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(_render_host)

CSRF_TRUSTED_ORIGINS = env_get('CSRF_TRUSTED_ORIGINS', '', cast=list)
if _render_host:
    CSRF_TRUSTED_ORIGINS.append(f'https://{_render_host}')

if SECRET_KEY == _INSECURE_DEV_KEY:
    logging.getLogger('apps').warning(
        'SECRET_KEY is not set: the public development key is in use. '
        'Define a long random SECRET_KEY environment variable.'
    )

# ─── HTTPS security ───────────────────────────────────────────────────────────
# Behind Render / any reverse proxy the request arrives as HTTP: trust X-Forwarded-Proto,
# otherwise SECURE_SSL_REDIRECT loops forever.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_SSL_REDIRECT = env_get('SECURE_SSL_REDIRECT', True, cast=bool)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# ─── Database (persistent connections avoid a new TCP/SSL handshake on every request) ───
DATABASES = {
    'default': dj_database_url.parse(env_get('DATABASE_URL'), conn_max_age=600, conn_health_checks=True)
}

# ─── Email ────────────────────────────────────────────────────────────────────
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = env_get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = env_get('EMAIL_PORT', 587, cast=int)
EMAIL_USE_TLS = env_get('EMAIL_USE_TLS', True, cast=bool)
EMAIL_HOST_USER = env_get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = env_get('EMAIL_HOST_PASSWORD', '')

# ─── Static files: gzip/brotli + content-hashed names (immutable 1-year cache) ───
STORAGES = {
    **STORAGES,
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage'},
}

# ─── Media: Cloudinary when configured (Render's disk is ephemeral) ───────────
USE_CLOUDINARY = bool(env_get('CLOUDINARY_URL', ''))
if USE_CLOUDINARY:
    INSTALLED_APPS = INSTALLED_APPS + ['cloudinary_storage', 'cloudinary']
    STORAGES['default'] = {'BACKEND': 'cloudinary_storage.storage.MediaCloudinaryStorage'}

# ─── Sentry (optional: only if the package and DSN are present) ───────────────
_sentry_dsn = env_get('SENTRY_DSN', '')
if _sentry_dsn:
    try:
        import sentry_sdk
        from sentry_sdk.integrations.django import DjangoIntegration

        sentry_sdk.init(
            dsn=_sentry_dsn,
            integrations=[DjangoIntegration()],
            traces_sample_rate=0.1,
            send_default_pii=False,
        )
    except ImportError:
        logging.getLogger('apps').warning('SENTRY_DSN is set but sentry-sdk is not installed.')

# ─── Logging ──────────────────────────────────────────────────────────────────
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {'console': {'class': 'logging.StreamHandler', 'formatter': 'verbose'}},
    'root': {'handlers': ['console'], 'level': 'WARNING'},
    'loggers': {
        'django': {'handlers': ['console'], 'level': 'ERROR', 'propagate': False},
        'apps': {'handlers': ['console'], 'level': 'WARNING', 'propagate': False},
    },
}
