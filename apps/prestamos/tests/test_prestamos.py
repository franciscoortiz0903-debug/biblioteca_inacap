import pytest
from apps.accounts.models import User
from apps.catalogo.models import Material,Ejemplar
from apps.prestamos.services import crear_prestamo
@pytest.mark.django_db
def test_only_staff_can_create_loan():
    student=User.objects.create_user(email="a@inacap.cl",password="ClaveSegura-123!",nombre="Alumno")
    other=User.objects.create_user(email="b@inacap.cl",password="ClaveSegura-123!",nombre="Otro")
    m=Material.objects.create(titulo="Python")
    e=Ejemplar.objects.create(identificador="EJ-1",codigo_barras="BC-1",material=m)
    with pytest.raises(PermissionError):
        crear_prestamo(actor=student,estudiante_id=other.pk,ejemplar_id=e.pk)
