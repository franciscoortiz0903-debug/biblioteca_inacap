"""Evita registrar dos pagos simultáneos para la misma multa."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import close_old_connections, connection, connections
from django.test import override_settings

from apps.accounts.models import User
from apps.catalogo.models import Ejemplar, Material
from apps.multas.models import Multa, PagoMulta
from apps.multas.services import registrar_pago
from apps.prestamos.models import Prestamo

pytestmark = [pytest.mark.django_db(transaction=True)]


def _mysql_only():
    if connection.vendor != "mysql":
        pytest.skip("Las pruebas de concurrencia requieren MySQL/MariaDB (InnoDB); SQLite no reproduce SELECT FOR UPDATE.")


def _pay(barrier, staff_id, fine_id):
    close_old_connections()
    try:
        staff = User.objects.get(pk=staff_id)
        barrier.wait(timeout=10)
        try:
            registrar_pago(actor=staff, multa_id=fine_id)
            return "pagada"
        except ValueError:
            return "rechazada"
    finally:
        connections.close_all()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_concurrent_payments_do_not_duplicate_the_payment_record():
    _mysql_only()
    staff = User.objects.create_user(
        email="caja.concurrente@inacap.cl",
        password="Clave-Segura-2026!",
        nombre="Bibliotecario",
        rol=User.Rol.BIBLIOTECARIO,
    )
    student = User.objects.create_user(
        email="deudor.concurrente@inacap.cl",
        password="Clave-Segura-2026!",
        nombre="Estudiante",
    )
    material = Material.objects.create(titulo="Pago concurrente")
    copy = Ejemplar.objects.create(
        identificador="EJ-PAGO-1", codigo_barras="BC-PAGO-1", material=material,
        estado=Ejemplar.Estado.PRESTADO,
    )
    loan = Prestamo.objects.create(
        estudiante=student, ejemplar=copy, registrado_por=staff,
        fecha_vencimiento="2026-11-01",
    )
    fine = Multa.objects.create(
        estudiante=student, prestamo=loan, concepto="ATRASO", monto=1500,
    )
    barrier = Barrier(2)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(_pay, barrier, staff.pk, fine.pk) for _ in range(2)]
        results = [future.result(timeout=30) for future in futures]

    fine.refresh_from_db()
    assert results.count("pagada") == 1
    assert fine.estado == Multa.Estado.PAGADA
    assert PagoMulta.objects.filter(multa=fine).count() == 1
