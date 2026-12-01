import base64, hashlib, hmac
from cryptography.fernet import Fernet
from django.conf import settings

def _fernet():
    key = settings.RUT_ENCRYPTION_KEY
    if not key: raise RuntimeError("RUT_ENCRYPTION_KEY no está configurada.")
    return Fernet(key.encode() if isinstance(key, str) else key)

def cifrar_rut(rut):
    return _fernet().encrypt(rut.strip().upper().encode()).decode()

def descifrar_rut(valor):
    return _fernet().decrypt(valor.encode()).decode()

def hash_rut(rut):
    key = settings.RUT_HASH_KEY
    if not key: raise RuntimeError("RUT_HASH_KEY no está configurada.")
    return hmac.new(key.encode(), rut.strip().upper().encode(), hashlib.sha256).hexdigest()
