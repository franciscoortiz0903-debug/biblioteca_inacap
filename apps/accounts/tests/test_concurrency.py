"""Pruebas reales de bloqueo concurrente; requieren MySQL/MariaDB."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import close_old_connections, connection, connections
from django.test import override_settings

from apps.accounts.models import User
from apps.accounts.services import registrar_fallo_login

pytestmark = [pytest.mark.django_db(transaction=True)]


def _mysql_only():
    if connection.vendor != "mysql":
        pytest.skip("Las pruebas de concurrencia requieren MySQL/MariaDB (InnoDB); SQLite no reproduce SELECT FOR UPDATE.")


def _parallel_call(barrier, fn, *args):
    close_old_connections()
    try:
        barrier.wait(timeout=10)
        return fn(*args)
    finally:
        connections.close_all()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_parallel_failed_logins_never_lose_counter_updates():
    _mysql_only()
    user = User.objects.create_user(
        email="lock.concurrente@inacap.cl",
        password="Clave-Segura-2026!",
        nombre="Cuenta concurrente",
    )
    workers = 8
    barrier = Barrier(workers)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_parallel_call, barrier, registrar_fallo_login, user.email, "127.0.0.1") for _ in range(workers)]
        for future in futures:
            future.result(timeout=20)

    user.refresh_from_db()
    assert user.bloqueada is True
    assert user.intentos_fallidos == 3

