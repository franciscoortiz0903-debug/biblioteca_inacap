"""Comprueba la asignación FIFO bajo solicitudes simultáneas."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.db import close_old_connections, connection, connections
from django.test import override_settings

from apps.accounts.models import User
from apps.catalogo.models import Ejemplar, Material
from apps.reservas.models import Reserva
from apps.reservas.services import asignar_siguiente_reserva

pytestmark = [pytest.mark.django_db(transaction=True)]


def _mysql_only():
    if connection.vendor != "mysql":
        pytest.skip("Las pruebas de concurrencia requieren MySQL/MariaDB (InnoDB); SQLite no reproduce SELECT FOR UPDATE.")


def _assign(barrier, material_id, copy_id):
    close_old_connections()
    try:
        barrier.wait(timeout=10)
        try:
            result = asignar_siguiente_reserva(material_id, copy_id)
            return result.pk if result else None
        except ValueError:
            return None
    finally:
        connections.close_all()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_concurrent_assignment_preserves_fifo_and_assigns_once():
    _mysql_only()
    material = Material.objects.create(titulo="Cola FIFO concurrente")
    students = [
        User.objects.create_user(email=f"fila{i}@inacap.cl", password="Clave-Segura-2026!", nombre=f"Fila {i}")
        for i in range(2)
    ]
    first = Reserva.objects.create(estudiante=students[0], material=material)
    second = Reserva.objects.create(estudiante=students[1], material=material)
    copy = Ejemplar.objects.create(identificador="EJ-FIFO-1", codigo_barras="BC-FIFO-1", material=material)
    barrier = Barrier(2)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(_assign, barrier, material.pk, copy.pk) for _ in range(2)]
        for future in futures:
            future.result(timeout=30)

    first.refresh_from_db()
    second.refresh_from_db()
    copy.refresh_from_db()
    assert first.estado == Reserva.Estado.DISPONIBLE
    assert first.ejemplar_id == copy.pk
    assert second.estado == Reserva.Estado.PENDIENTE
    assert copy.estado == Ejemplar.Estado.RESERVADO


def _create_reservation(barrier, student_id, material_id):
    from apps.reservas.services import crear_reserva
    close_old_connections()
    try:
        student = User.objects.get(pk=student_id)
        barrier.wait(timeout=10)
        try:
            crear_reserva(actor=student, material_id=material_id)
            return "creada"
        except ValueError:
            return "rechazada"
    finally:
        connections.close_all()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
def test_same_student_cannot_create_duplicate_reservations_concurrently():
    _mysql_only()
    student = User.objects.create_user(
        email="reserva.duplicada@inacap.cl",
        password="Clave-Segura-2026!",
        nombre="Estudiante",
    )
    material = Material.objects.create(titulo="Reserva duplicada concurrente")
    barrier = Barrier(2)

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(_create_reservation, barrier, student.pk, material.pk) for _ in range(2)]
        results = [future.result(timeout=30) for future in futures]

    assert results.count("creada") == 1
    assert Reserva.objects.filter(
        estudiante=student,
        material=material,
        estado__in=[Reserva.Estado.PENDIENTE, Reserva.Estado.DISPONIBLE],
    ).count() == 1
