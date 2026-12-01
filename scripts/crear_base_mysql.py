"""Crea la base de datos y el usuario de la aplicación en MySQL/MariaDB (WampServer).

Se puede ejecutar las veces que quieras: si todo ya existe, no hace nada.
Usa la cuenta administradora (root; en WampServer viene sin contraseña). La contraseña
de root NO se guarda en ningún archivo: se toma de MYSQL_ADMIN_PASSWORD o se pregunta.
"""
from getpass import getpass
from pathlib import Path
import os
import re
import sys

import MySQLdb
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def env(clave, defecto=""):
    return os.getenv(clave, defecto).strip()


NOMBRE = env("DB_NAME", "biblioteca")
USUARIO = env("DB_USER", "biblioteca_app")
CLAVE = env("DB_PASSWORD")
HOST = env("DB_HOST", "127.0.0.1")
PUERTO = int(env("DB_PORT", "3306") or 3306)
ADMIN = env("MYSQL_ADMIN_USER", "root")

for etiqueta, valor in (("DB_NAME", NOMBRE), ("DB_USER", USUARIO)):
    if not re.fullmatch(r"[A-Za-z0-9_]{1,32}", valor):
        sys.exit(f"{etiqueta} solo puede tener letras, números y guion bajo (máx. 32).")
if not CLAVE:
    sys.exit("Falta DB_PASSWORD en .env. Ejecuta primero scripts/preparar_local.py.")


def conectar(usuario, clave, base=None):
    opciones = dict(host=HOST, port=PUERTO, user=usuario, password=clave,
                    connect_timeout=5, charset="utf8mb4")
    if base:
        opciones["database"] = base
    return MySQLdb.connect(**opciones)


def sin_servidor(error):
    # 2002/2003: no hay servidor escuchando en ese host/puerto.
    return error.args and error.args[0] in (2002, 2003)


def mensaje_sin_servidor():
    return (f"No se pudo conectar a MySQL en {HOST}:{PUERTO}. Abre WampServer y espera a que "
            "el icono de la bandeja esté VERDE. Si tu MySQL usa otro puerto, cambia DB_PORT en .env.")


# 1) ¿Ya está todo listo? Entonces no se necesita la cuenta administradora.
try:
    conectar(USUARIO, CLAVE, NOMBRE).close()
    print("La base de datos y el usuario de la aplicación ya están listos.")
    sys.exit(0)
except MySQLdb.OperationalError as error:
    if sin_servidor(error):
        sys.exit(mensaje_sin_servidor())

# 2) Crear base y usuario con la cuenta administradora.
clave_admin = os.getenv("MYSQL_ADMIN_PASSWORD", "")
try:
    conexion = conectar(ADMIN, clave_admin)
except MySQLdb.OperationalError as error:
    if sin_servidor(error):
        sys.exit(mensaje_sin_servidor())
    if error.args[0] != 1045:
        raise
    print(f"MySQL rechazó al usuario {ADMIN} con la contraseña vacía.")
    clave_admin = getpass(f"Contraseña de {ADMIN} en MySQL (no se guarda): ")
    conexion = conectar(ADMIN, clave_admin)

cursor = conexion.cursor()
# En GRANT, "_" y "%" del nombre de la base son comodines: se escapan para que sea el nombre exacto.
base_grant = NOMBRE.replace("_", "\\_")
cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{NOMBRE}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
for host in ("localhost", "127.0.0.1"):
    cursor.execute("CREATE USER IF NOT EXISTS %s@%s IDENTIFIED BY %s", (USUARIO, host, CLAVE))
    cursor.execute("ALTER USER %s@%s IDENTIFIED BY %s", (USUARIO, host, CLAVE))
    cursor.execute(f"GRANT ALL PRIVILEGES ON `{base_grant}`.* TO %s@%s", (USUARIO, host))
    # Permite a pytest crear/borrar la base temporal test_<nombre>.
    cursor.execute(f"GRANT ALL PRIVILEGES ON `test\\_{base_grant}`.* TO %s@%s", (USUARIO, host))
conexion.commit()
cursor.close()
conexion.close()
print(f"Listo: base \"{NOMBRE}\" y usuario \"{USUARIO}\" creados/actualizados en MySQL.")
