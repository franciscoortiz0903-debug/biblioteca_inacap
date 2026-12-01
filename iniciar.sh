#!/usr/bin/env bash
set -Eeuo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"
fail() { echo -e "\nERROR: $1" >&2; exit 1; }

command -v python3 >/dev/null 2>&1 || fail "Instala Python 3.11 o superior."
python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,11) else 1)' || fail "Se requiere Python 3.11 o superior."

if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv || fail "No pude crear .venv. Instala el paquete de venv de Python."
fi
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements/development.txt

.venv/bin/python scripts/preparar_local.py
.venv/bin/python scripts/crear_base_mysql.py || fail "No se pudo preparar MySQL/MariaDB. Confirma que el servicio esté iniciado y revisa DB_HOST y DB_PORT en .env."
.venv/bin/python manage.py check || fail "Django detectó errores de configuración."
.venv/bin/python manage.py migrate || fail "No se pudo migrar. Revisa DB_HOST, DB_PORT, DB_USER y DB_PASSWORD en .env."

echo -e "\nBiblioteca INACAP disponible en https://127.0.0.1:8000/"
echo "El navegador advertirá que el certificado es autofirmado; es normal en desarrollo local."
echo -e "Presiona Ctrl+C para detener Django. MySQL seguirá ejecutándose.\n"
exec .venv/bin/python manage.py runserver_plus --cert-file localhost.crt 127.0.0.1:8000
