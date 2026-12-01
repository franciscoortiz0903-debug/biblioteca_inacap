import pytest
from apps.accounts.models import User
from apps.catalogo.models import Material, Ejemplar
from apps.prestamos.services import crear_prestamo, devolver_prestamo
from apps.reservas.models import Reserva
from apps.reservas.services import crear_reserva, cancelar_reserva


def _escenario_con_cola():
    """Ejemplar prestado a D; A y B reservan; D devuelve -> reserva de A queda DISPONIBLE."""
    clave = "ClaveSegura-123!"
    biblio = User.objects.create_user(email="biblio.cola@inacap.cl", password=clave, nombre="Biblio", rol=User.Rol.BIBLIOTECARIO)
    d = User.objects.create_user(email="d.cola@inacap.cl", password=clave, nombre="D")
    a = User.objects.create_user(email="a.cola@inacap.cl", password=clave, nombre="A")
    b = User.objects.create_user(email="b.cola@inacap.cl", password=clave, nombre="B")
    m = Material.objects.create(titulo="Material con cola")
    e = Ejemplar.objects.create(identificador="COLA-1", codigo_barras="COLA-BC-1", material=m, estado=Ejemplar.Estado.DISPONIBLE)
    prestamo = crear_prestamo(actor=biblio, estudiante_id=d.pk, ejemplar_id=e.pk)
    ra = crear_reserva(actor=a, material_id=m.pk)
    rb = crear_reserva(actor=b, material_id=m.pk)
    devolver_prestamo(actor=biblio, prestamo_id=prestamo.pk)
    return biblio, a, b, e, ra, rb


@pytest.mark.django_db
def test_cancelar_reserva_disponible_pasa_la_siguiente_de_la_cola():
    biblio, a, b, e, ra, rb = _escenario_con_cola()
    ra.refresh_from_db(); e.refresh_from_db()
    assert ra.estado == Reserva.Estado.DISPONIBLE
    assert e.estado == Ejemplar.Estado.RESERVADO

    cancelar_reserva(actor=a, reserva_id=ra.pk)

    ra.refresh_from_db(); rb.refresh_from_db(); e.refresh_from_db()
    assert ra.estado == Reserva.Estado.CANCELADA
    assert rb.estado == Reserva.Estado.DISPONIBLE
    assert rb.ejemplar_id == e.pk
    assert e.estado == Ejemplar.Estado.RESERVADO


@pytest.mark.django_db
def test_crear_prestamo_con_reserva_la_deja_convertida_y_ejemplar_prestado():
    biblio, a, b, e, ra, rb = _escenario_con_cola()

    prestamo = crear_prestamo(actor=biblio, estudiante_id=a.pk, ejemplar_id=e.pk, reserva_id=ra.pk)

    ra.refresh_from_db(); rb.refresh_from_db(); e.refresh_from_db()
    assert prestamo.estudiante_id == a.pk
    assert ra.estado == Reserva.Estado.CONVERTIDA
    assert e.estado == Ejemplar.Estado.PRESTADO
    assert rb.estado == Reserva.Estado.PENDIENTE
