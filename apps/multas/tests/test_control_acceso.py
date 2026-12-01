import pytest
from django.urls import reverse

from apps.accounts.models import User
from apps.catalogo.models import Material, Ejemplar
from apps.prestamos.models import Prestamo
from apps.multas.models import Multa, PagoMulta


def crear_multa(sufijo):
    clave = "ClaveSegura-123!"

    staff = User.objects.create_user(
        email=f"biblio.{sufijo}@inacap.cl",
        password=clave,
        nombre="Bibliotecario",
        rol=User.Rol.BIBLIOTECARIO,
    )
    alumno = User.objects.create_user(
        email=f"alumno.{sufijo}@inacap.cl",
        password=clave,
        nombre="Alumno",
    )
    material = Material.objects.create(titulo=f"Material {sufijo}")
    ejemplar = Ejemplar.objects.create(
        identificador=f"EJ-{sufijo}",
        codigo_barras=f"BC-{sufijo}",
        material=material,
        estado=Ejemplar.Estado.PRESTADO,
    )
    prestamo = Prestamo.objects.create(
        estudiante=alumno,
        ejemplar=ejemplar,
        registrado_por=staff,
        fecha_vencimiento="2026-11-20",
    )
    multa = Multa.objects.create(
        estudiante=alumno,
        prestamo=prestamo,
        concepto="ATRASO",
        monto=1500,
    )
    return staff, alumno, multa


@pytest.mark.django_db
def test_estudiante_solo_ve_sus_multas(client):
    _, alumno1, multa1 = crear_multa("aislamiento1")
    _, alumno2, multa2 = crear_multa("aislamiento2")

    client.force_login(alumno1)
    response = client.get(reverse("multas:lista"))

    assert response.status_code == 200
    multas = response.context["multas"]
    assert multa1 in multas
    assert multa2 not in multas


@pytest.mark.django_db
def test_estudiante_no_puede_pagar_multa(client):
    _, alumno, multa = crear_multa("nopaga")
    client.force_login(alumno)

    response = client.post(
        reverse("multas:pagar", kwargs={"pk": multa.pk}),
        {"referencia": "INTENTO-NO-AUTORIZADO"},
    )

    assert response.status_code == 302
    multa.refresh_from_db()
    assert multa.estado == Multa.Estado.PENDIENTE
    assert not PagoMulta.objects.filter(multa=multa).exists()


@pytest.mark.django_db
def test_usuario_anonimo_no_puede_pagar(client):
    _, _, multa = crear_multa("anonimo")

    response = client.post(
        reverse("multas:pagar", kwargs={"pk": multa.pk}),
        {"referencia": "INTENTO-ANONIMO"},
    )

    assert response.status_code == 302
    multa.refresh_from_db()
    assert multa.estado == Multa.Estado.PENDIENTE
    assert not PagoMulta.objects.filter(multa=multa).exists()


@pytest.mark.django_db
def test_get_no_puede_registrar_pago(client):
    staff, _, multa = crear_multa("get")
    client.force_login(staff)

    response = client.get(
        reverse("multas:pagar", kwargs={"pk": multa.pk})
    )

    assert response.status_code == 403
    multa.refresh_from_db()
    assert multa.estado == Multa.Estado.PENDIENTE
    assert not PagoMulta.objects.filter(multa=multa).exists()


@pytest.mark.django_db
def test_bibliotecario_puede_pagar_multa(client):
    staff, _, multa = crear_multa("pago")
    client.force_login(staff)

    response = client.post(
        reverse("multas:pagar", kwargs={"pk": multa.pk}),
        {"referencia": "PAGO-PRUEBA"},
    )

    assert response.status_code == 302
    multa.refresh_from_db()
    assert multa.estado == Multa.Estado.PAGADA
    assert PagoMulta.objects.filter(
        multa=multa,
        registrado_por=staff,
    ).exists()
