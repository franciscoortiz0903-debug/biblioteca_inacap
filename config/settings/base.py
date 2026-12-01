import os
import urllib.parse
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "unsafe-development-key-change-me")
DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() == "true"
ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("DJANGO_CSRF_TRUSTED_ORIGINS", "https://localhost:8000,https://127.0.0.1:8000").split(",")
    if origin.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "apps.auditoria", "apps.accounts", "apps.catalogo", "apps.configuracion",
    "apps.notificaciones", "apps.reservas", "apps.prestamos", "apps.multas", "apps.reportes",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# MySQL 8 / MariaDB 10.5+ (WampServer en Windows 11). Driver: mysqlclient.
# SELECT ... FOR UPDATE (bloqueos de fila de los servicios) requiere InnoDB, que es el motor por defecto.
DB_OPTIONS = {
    "charset": "utf8mb4",
    "connect_timeout": 5,
    # WampServer puede traer MyISAM como motor por defecto: no tiene transacciones ni bloqueos de fila.
    # Se fuerza InnoDB para que select_for_update y las claves foráneas funcionen.
    "init_command": "SET default_storage_engine=INNODB, sql_mode='STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION'",
    # Evita lecturas con "foto" antigua dentro de una transacción (clave para los bloqueos).
    "isolation_level": "read committed",
}
DATABASE_URL = os.getenv("DATABASE_URL", "")
if DATABASE_URL:
    parsed = urllib.parse.urlparse(DATABASE_URL)
    if parsed.scheme not in ("mysql", "mariadb"):
        raise ImproperlyConfigured("Este proyecto utiliza MySQL. DATABASE_URL debe comenzar con mysql://")
    _db = {
        "NAME": urllib.parse.unquote(parsed.path.lstrip("/")),
        "USER": urllib.parse.unquote(parsed.username or ""),
        "PASSWORD": urllib.parse.unquote(parsed.password or ""),
        "HOST": parsed.hostname or "127.0.0.1",
        "PORT": str(parsed.port or 3306),
    }
else:
    _db = {
        "NAME": os.getenv("DB_NAME", "biblioteca"),
        "USER": os.getenv("DB_USER", "biblioteca_app"),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "PORT": os.getenv("DB_PORT", "3306"),
    }
DATABASES = {"default": {
    "ENGINE": "django.db.backends.mysql",
    **_db,
    "CONN_MAX_AGE": 60,
    "OPTIONS": DB_OPTIONS,
    "TEST": {"CHARSET": "utf8mb4", "COLLATION": "utf8mb4_unicode_ci"},
}}
# MySQL no soporta índices únicos parciales (UniqueConstraint con condition): Django los omite en
# las migraciones. Las reglas "un préstamo abierto por ejemplar" y "una reserva activa por
# estudiante/material" siguen garantizadas por los servicios (select_for_update + validaciones).
SILENCED_SYSTEM_CHECKS = ["models.W036"]

AUTH_USER_MODEL = "accounts.User"
AUTHENTICATION_BACKENDS = ["apps.accounts.backends.EmailBackend"]
# BCrypt-SHA256 incluye salt aleatorio; Argon2 y PBKDF2 permiten verificar
# hashes existentes y facilitan una transición sin invalidar contraseñas.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.BCryptSHA256PasswordHasher",
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "es-cl"
TIME_ZONE = "America/Santiago"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "accounts:login"
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 3600
SESSION_SAVE_EVERY_REQUEST = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST = os.getenv("EMAIL_HOST", "")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True").lower() == "true"
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "no-reply@biblioteca.local")
PASSWORD_RESET_TIMEOUT = 1800
RUT_ENCRYPTION_KEY = os.getenv("RUT_ENCRYPTION_KEY", "")
RUT_HASH_KEY = os.getenv("RUT_HASH_KEY", "")
AXES_ENABLED = False
LOGIN_RATE_LIMIT = "10/h"
# Parámetros iniciales ajustables por Administrador desde el módulo Configuración.