from pathlib import Path
import re
import secrets
from cryptography.fernet import Fernet

ROOT = Path(__file__).resolve().parents[1]
env_file = ROOT / ".env"
example = ROOT / ".env.example"

if not env_file.exists():
    env_file.write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
    print("Se creó .env desde .env.example.")

content = env_file.read_text(encoding="utf-8")
generated = {
    "DJANGO_SECRET_KEY": secrets.token_urlsafe(50),
    "RUT_ENCRYPTION_KEY": Fernet.generate_key().decode("ascii"),
    "RUT_HASH_KEY": secrets.token_urlsafe(48),
    # Solo letras, números, "-" y "_": no necesita comillas en .env ni en la URL.
    "DB_PASSWORD": secrets.token_urlsafe(24),
}
# Valores que se consideran "sin configurar" y se reemplazan por uno generado.
vacios = {"", "CAMBIAR_ESTA_CLAVE"}
for key, value in generated.items():
    pattern = rf"(?m)^{re.escape(key)}=.*$"
    found = re.search(pattern, content)
    if found:
        current = found.group(0).split("=", 1)[1].strip()
        if current in vacios:
            content = re.sub(pattern, lambda _m, k=key, v=value: f"{k}={v}", content)
    else:
        content += f"\n{key}={value}\n"
env_file.write_text(content, encoding="utf-8")
print("Claves locales verificadas en .env.")
