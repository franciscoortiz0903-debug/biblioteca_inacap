"""Evita que dos bibliotecarios presten la misma copia simultáneamente."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import close_old_connections, connection, connections
from django.test import override_settings

from apps.accounts.models import User
from apps.catalogo.models import Ejemplar, Material
from apps.prestamos.models import Prestamo
from apps.prestamos.services import crear_prestamo

pytestmark = [pytest.mark.django_db(transaction=True)]


def _mysql_only():
    if connection.vendor != "mysql":
        pytest.skip("Las pruebas de concurrencia requieren MySQL/MariaDB (InnoDB); SQLite no reproduce SELECT FOR UPDATE.")


def _create_loan(barrier, staff_id, student_id, copy_id):
    close_old_connections()
    try:
        staff = User.objects.get(pk=staff_id)
        barrier.wait(timeout=10)
        try:
            crear_prestamo(actor=staff, estudiante_id=student_id, ejemplar_id=copy_id)
            return "creado"
        except ValueError:
            # El segundo proceso debe observar el ejemplar ya prestado.
            return "rechazado"
    finally:
        connections.close_all()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_two_librarians_cannot_loan_the_same_copy_at_once():
    _mysql_only()
    staff = User.objects.create_user(
        email="bibliotecario.concurrente@inacap.cl",
        password="Clave-Segura-2026!",
        nombre="Bibliotecario",
        rol=User.Rol.BIBLIOTECARIO,
    )
    students = [
        User.objects.create_user(email=f"alumno{i}@inacap.cl", password="Clave-Segura-2026!", nombre=f"Alumno {i}")
        for i in range(2)
    ]
    material = Material.objects.create(titulo="Prueba de concurrencia")
    copy = Ejemplar.objects.create(identificador="EJ-CONC-1", codigo_barras="BC-CONC-1", material=material)
    barrier = Barrier(2)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(_create_loan, barrier, staff.pk, student.pk, copy.pk) for student in students]
        results = [future.result(timeout=30) for future in futures]

    copy.refresh_from_db()
    assert results.count("creado") == 1
    assert Prestamo.objects.filter(ejemplar=copy, estado__in=[Prestamo.Estado.ACTIVO, Prestamo.Estado.ATRASADO]).count() == 1
    assert copy.estado == Ejemplar.Estado.PRESTADO
