from .base import *
DEBUG = False
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
if not ALLOWED_HOSTS:
    raise RuntimeError("DJANGO_ALLOWED_HOSTS debe configurarse en producción.")
if SECRET_KEY == "unsafe-development-key-change-me":
    raise RuntimeError("Debe configurar DJANGO_SECRET_KEY en producción.")
if not RUT_ENCRYPTION_KEY or not RUT_HASH_KEY:
    raise RuntimeError("Debe configurar las claves de cifrado y búsqueda del RUT.")

# Correo real: sin SMTP la recuperación de contraseña no llegaría a nadie.
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
if not EMAIL_HOST:
    raise RuntimeError("Debe configurar EMAIL_HOST (y credenciales SMTP) en producción.")

# Archivos estáticos servidos por whitenoise (requiere: python manage.py collectstatic).
MIDDLEWARE = list(MIDDLEWARE)
_i = MIDDLEWARE.index("django.middleware.security.SecurityMiddleware") + 1
MIDDLEWARE.insert(_i, "whitenoise.middleware.WhiteNoiseMiddleware")
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
