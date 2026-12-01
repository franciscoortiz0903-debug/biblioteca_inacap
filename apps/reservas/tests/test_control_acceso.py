import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.catalogo.models import Material
from apps.reservas.models import Reserva


@pytest.fixture
def usuarios():
    a = User.objects.create_user(
        email="reserva_a@inacap.cl",
        password="ClaveSegura-123!",
        nombre="Estudiante A",
    )
    b = User.objects.create_user(
        email="reserva_b@inacap.cl",
        password="ClaveSegura-123!",
        nombre="Estudiante B",
    )
    bibliotecario = User.objects.create_user(
        email="reserva_biblio@inacap.cl",
        password="ClaveSegura-123!",
        nombre="Bibliotecario",
        rol=User.Rol.BIBLIOTECARIO,
    )
    return a, b, bibliotecario


@pytest.fixture
def reserva(usuarios):
    a, _, _ = usuarios
    material = Material.objects.create(titulo="Material de prueba")
    return Reserva.objects.create(estudiante=a, material=material)


@pytest.mark.django_db
def test_estudiante_solo_ve_sus_reservas(client, usuarios, reserva):
    _, b, _ = usuarios
    client.force_login(b)

    response = client.get(reverse("reservas:lista"))

    assert response.status_code == 200
    assert reserva not in response.context["reservas"]


@pytest.mark.django_db
def test_estudiante_no_puede_cancelar_reserva_ajena(
    client, usuarios, reserva
):
    _, b, _ = usuarios
    client.force_login(b)

    client.post(reverse("reservas:cancelar", args=[reserva.pk]))

    reserva.refresh_from_db()
    assert reserva.estado == Reserva.Estado.PENDIENTE
    assert reserva.cancelada_en is None


@pytest.mark.django_db
def test_estudiante_propietario_puede_cancelar_su_reserva(
    client, usuarios, reserva
):
    a, _, _ = usuarios
    client.force_login(a)

    client.post(reverse("reservas:cancelar", args=[reserva.pk]))

    reserva.refresh_from_db()
    assert reserva.estado == Reserva.Estado.CANCELADA


@pytest.mark.django_db
def test_bibliotecario_puede_cancelar_reserva(
    client, usuarios, reserva
):
    _, _, bibliotecario = usuarios
    client.force_login(bibliotecario)

    client.post(reverse("reservas:cancelar", args=[reserva.pk]))

    reserva.refresh_from_db()
    assert reserva.estado == Reserva.Estado.CANCELADA


@pytest.mark.django_db
def test_usuario_no_estudiante_no_puede_crear_reserva(
    client, usuarios, reserva
):
    _, _, bibliotecario = usuarios
    client.force_login(bibliotecario)

    response = client.post(
        reverse("reservas:crear", args=[reserva.material_id])
    )

    material = reserva.material
    assert not Reserva.objects.filter(
        estudiante=bibliotecario,
        material=material,
    ).exists()


@pytest.mark.django_db
@pytest.mark.parametrize("accion", ["crear", "cancelar"])
def test_reservas_rechaza_get(client, usuarios, reserva, accion):
    _, _, bibliotecario = usuarios
    client.force_login(bibliotecario)

    if accion == "crear":
        url = reverse("reservas:crear", args=[reserva.material_id])
    else:
        url = reverse("reservas:cancelar", args=[reserva.pk])

    response = client.get(url)
    assert response.status_code == 403
