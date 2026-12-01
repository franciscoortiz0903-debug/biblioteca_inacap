import pytest
from apps.accounts.models import User
from apps.catalogo.models import Material, Ejemplar
from apps.multas.models import Multa
from apps.multas.services import registrar_pago
from apps.prestamos.services import crear_prestamo, devolver_prestamo


@pytest.mark.django_db
def test_multa_pendiente_bloquea_prestamo_y_pagarla_lo_libera():
    clave = "ClaveSegura-123!"
    biblio = User.objects.create_user(email="biblio.multa@inacap.cl", password=clave, nombre="Biblio", rol=User.Rol.BIBLIOTECARIO)
    alumno = User.objects.create_user(email="alumno.multa@inacap.cl", password=clave, nombre="Alumno")
    m1 = Material.objects.create(titulo="Material multa 1")
    m2 = Material.objects.create(titulo="Material multa 2")
    e1 = Ejemplar.objects.create(identificador="MUL-1", codigo_barras="MUL-BC-1", material=m1, estado=Ejemplar.Estado.DISPONIBLE)
    e2 = Ejemplar.objects.create(identificador="MUL-2", codigo_barras="MUL-BC-2", material=m2, estado=Ejemplar.Estado.DISPONIBLE)

    # Préstamo devuelto + multa pendiente puesta a mano (sin préstamos abiertos ni atrasados)
    p = crear_prestamo(actor=biblio, estudiante_id=alumno.pk, ejemplar_id=e1.pk)
    devolver_prestamo(actor=biblio, prestamo_id=p.pk)
    multa = Multa.objects.create(estudiante=alumno, prestamo=p, concepto="ATRASO", monto=1500)

    with pytest.raises(ValueError, match="multas pendientes"):
        crear_prestamo(actor=biblio, estudiante_id=alumno.pk, ejemplar_id=e2.pk)
    e2.refresh_from_db()
    assert e2.estado == Ejemplar.Estado.DISPONIBLE

    # Al pagar la multa, el candado se libera
    registrar_pago(actor=biblio, multa_id=multa.pk)
    multa.refresh_from_db()
    assert multa.estado == Multa.Estado.PAGADA

    p2 = crear_prestamo(actor=biblio, estudiante_id=alumno.pk, ejemplar_id=e2.pk)
    assert p2.ejemplar_id == e2.pk
