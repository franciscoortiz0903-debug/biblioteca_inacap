import pytest
from datetime import timedelta
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.catalogo.models import Material, Ejemplar
from apps.prestamos.models import Prestamo


@pytest.fixture
def usuarios():
    estudiante_a = User.objects.create_user(
        email="seguridad_a@inacap.cl",
        password="ClaveSegura-123!",
        nombre="Estudiante A",
        rol=User.Rol.ESTUDIANTE,
    )
    estudiante_b = User.objects.create_user(
        email="seguridad_b@inacap.cl",
        password="ClaveSegura-123!",
        nombre="Estudiante B",
        rol=User.Rol.ESTUDIANTE,
    )
    bibliotecario = User.objects.create_user(
        email="seguridad_biblio@inacap.cl",
        password="ClaveSegura-123!",
        nombre="Bibliotecario",
        rol=User.Rol.BIBLIOTECARIO,
    )
    return estudiante_a, estudiante_b, bibliotecario


@pytest.fixture
def prestamo_activo(usuarios):
    estudiante_a, _, bibliotecario = usuarios
    material = Material.objects.create(titulo="Material de seguridad")
    ejemplar = Ejemplar.objects.create(
        identificador="SEG-001",
        codigo_barras="SEG-BC-001",
        material=material,
        estado=Ejemplar.Estado.PRESTADO,
    )
    return Prestamo.objects.create(
        estudiante=estudiante_a,
        ejemplar=ejemplar,
        registrado_por=bibliotecario,
        estado=Prestamo.Estado.ACTIVO,
        fecha_vencimiento=timezone.localdate() + timedelta(days=7),
    )


@pytest.mark.django_db
def test_estudiante_solo_ve_sus_prestamos(client, usuarios, prestamo_activo):
    estudiante_a, estudiante_b, _ = usuarios
    client.force_login(estudiante_b)

    response = client.get(reverse("prestamos:lista"))

    assert response.status_code == 200
    assert prestamo_activo not in response.context["prestamos"]


@pytest.mark.django_db
def test_estudiante_no_puede_devolver_prestamo_ajeno(
    client, usuarios, prestamo_activo
):
    _, estudiante_b, _ = usuarios
    client.force_login(estudiante_b)

    response = client.post(
        reverse("prestamos:devolver", args=[prestamo_activo.pk]),
        {"condicion": "BUENA"},
    )

    prestamo_activo.refresh_from_db()
    assert prestamo_activo.estado == Prestamo.Estado.ACTIVO
    assert prestamo_activo.fecha_devolucion is None


@pytest.mark.django_db
def test_estudiante_no_puede_renovar_prestamo_ajeno(
    client, usuarios, prestamo_activo
):
    _, estudiante_b, _ = usuarios
    client.force_login(estudiante_b)

    vencimiento_original = prestamo_activo.fecha_vencimiento
    response = client.post(
        reverse("prestamos:renovar", args=[prestamo_activo.pk])
    )

    prestamo_activo.refresh_from_db()
    assert prestamo_activo.fecha_vencimiento == vencimiento_original
    assert prestamo_activo.renovaciones == 0


@pytest.mark.django_db
def test_estudiante_no_puede_crear_prestamos(client, usuarios):
    estudiante_a, _, _ = usuarios
    client.force_login(estudiante_a)

    response = client.get(reverse("prestamos:crear"))

    assert response.status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("accion", ["devolver", "renovar"])
def test_operaciones_sensibles_rechazan_get(
    client, usuarios, prestamo_activo, accion
):
    estudiante_a, _, bibliotecario = usuarios
    client.force_login(bibliotecario)

    response = client.get(
        reverse(f"prestamos:{accion}", args=[prestamo_activo.pk])
    )

    assert response.status_code == 403
