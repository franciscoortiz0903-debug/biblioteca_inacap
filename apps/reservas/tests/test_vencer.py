from datetime import timedelta
import pytest
from django.utils import timezone
from apps.accounts.models import User
from apps.catalogo.models import Material, Ejemplar
from apps.prestamos.services import crear_prestamo, devolver_prestamo
from apps.reservas.models import Reserva
from apps.reservas.services import crear_reserva, vencer_reservas


@pytest.mark.django_db
def test_vencer_reserva_pasa_la_siguiente_de_la_cola():
    clave = "ClaveSegura-123!"
    biblio = User.objects.create_user(email="biblio.venc@inacap.cl", password=clave, nombre="Biblio", rol=User.Rol.BIBLIOTECARIO)
    d = User.objects.create_user(email="d.venc@inacap.cl", password=clave, nombre="D")
    a = User.objects.create_user(email="a.venc@inacap.cl", password=clave, nombre="A")
    b = User.objects.create_user(email="b.venc@inacap.cl", password=clave, nombre="B")
    m = Material.objects.create(titulo="Material vencimiento")
    e = Ejemplar.objects.create(identificador="VENC-1", codigo_barras="VENC-BC-1", material=m, estado=Ejemplar.Estado.DISPONIBLE)
    prestamo = crear_prestamo(actor=biblio, estudiante_id=d.pk, ejemplar_id=e.pk)
    ra = crear_reserva(actor=a, material_id=m.pk)
    rb = crear_reserva(actor=b, material_id=m.pk)
    devolver_prestamo(actor=biblio, prestamo_id=prestamo.pk)

    # La reserva de A venció ayer
    Reserva.objects.filter(pk=ra.pk).update(vence_en=timezone.now() - timedelta(days=1))

    assert vencer_reservas() == 1

    ra.refresh_from_db(); rb.refresh_from_db(); e.refresh_from_db()
    assert ra.estado == Reserva.Estado.VENCIDA
    assert rb.estado == Reserva.Estado.DISPONIBLE
    assert rb.ejemplar_id == e.pk
    assert e.estado == Ejemplar.Estado.RESERVADO
