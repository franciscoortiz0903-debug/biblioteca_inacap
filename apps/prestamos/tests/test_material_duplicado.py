import pytest
from apps.accounts.models import User
from apps.catalogo.models import Material, Ejemplar
from apps.prestamos.services import crear_prestamo


@pytest.mark.django_db
def test_prestamo_rechaza_segundo_ejemplar_del_mismo_material():
    biblio = User.objects.create_user(email="biblio.dup@inacap.cl", password="ClaveSegura-123!", nombre="Biblio", rol=User.Rol.BIBLIOTECARIO)
    alumno = User.objects.create_user(email="alumno.dup@inacap.cl", password="ClaveSegura-123!", nombre="Alumno")
    m = Material.objects.create(titulo="Material duplicado")
    e1 = Ejemplar.objects.create(identificador="DUP-1", codigo_barras="DUP-BC-1", material=m, estado=Ejemplar.Estado.DISPONIBLE)
    e2 = Ejemplar.objects.create(identificador="DUP-2", codigo_barras="DUP-BC-2", material=m, estado=Ejemplar.Estado.DISPONIBLE)
    crear_prestamo(actor=biblio, estudiante_id=alumno.pk, ejemplar_id=e1.pk)
    with pytest.raises(ValueError, match="ya tiene un préstamo abierto"):
        crear_prestamo(actor=biblio, estudiante_id=alumno.pk, ejemplar_id=e2.pk)
    e2.refresh_from_db()
    assert e2.estado == Ejemplar.Estado.DISPONIBLE
