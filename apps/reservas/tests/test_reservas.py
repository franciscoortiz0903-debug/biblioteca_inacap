import pytest
from apps.accounts.models import User
from apps.catalogo.models import Material
from apps.reservas.services import crear_reserva
@pytest.mark.django_db
def test_student_can_reserve_when_no_copy_available():
    student=User.objects.create_user(email="a@inacap.cl",password="ClaveSegura-123!",nombre="Alumno")
    m=Material.objects.create(titulo="Bases de datos")
    r=crear_reserva(actor=student,material_id=m.pk)
    assert r.estado=="PENDIENTE"
