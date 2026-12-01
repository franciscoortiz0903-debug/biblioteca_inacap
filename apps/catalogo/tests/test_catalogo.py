import pytest
from apps.accounts.models import User
from apps.catalogo.models import Material,Ejemplar
from apps.catalogo.services import gestionar_baja_ejemplar
@pytest.mark.django_db
def test_baja_requires_reason_and_rejects_lent_copy():
    staff=User.objects.create_user(email="biblio@inacap.cl",password="ClaveSegura-123!",nombre="Bibliotecario",rol="BIBLIOTECARIO")
    m=Material.objects.create(titulo="Redes")
    e=Ejemplar.objects.create(identificador="EJ-1",codigo_barras="BC-1",material=m,estado="PRESTADO")
    with pytest.raises(ValueError): gestionar_baja_ejemplar(actor=staff,ejemplar_id=e.pk,motivo="Retiro")
