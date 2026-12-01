import pytest
from django.test import Client
from django.urls import reverse
from apps.accounts.models import User
from apps.accounts.services import registrar_fallo_login, desbloquear_cuenta
from apps.auditoria.models import EventoAuditoria

@pytest.mark.django_db
def test_three_failed_attempts_lock_indefinitely():
    u=User.objects.create_user(email="alumno@inacap.cl",password="ClaveSegura-123!",nombre="Alumno")
    for _ in range(3): registrar_fallo_login(u.email,"127.0.0.1")
    u.refresh_from_db()
    assert u.bloqueada is True
    assert u.intentos_fallidos == 3

@pytest.mark.django_db
def test_admin_unlock_is_audited():
    admin=User.objects.create_superuser(email="admin@inacap.cl",password="Admin-Segura-123!",nombre="Admin")
    u=User.objects.create_user(email="alumno@inacap.cl",password="ClaveSegura-123!",nombre="Alumno",bloqueada=True,intentos_fallidos=3)
    desbloquear_cuenta(actor=admin,usuario_id=u.pk,motivo="Verificación de identidad realizada")
    u.refresh_from_db()
    assert not u.bloqueada and u.intentos_fallidos == 0
    assert EventoAuditoria.objects.filter(accion="CUENTA_DESBLOQUEADA",objeto_id=str(u.pk)).exists()

@pytest.mark.django_db
def test_student_cannot_unlock_account():
    student=User.objects.create_user(email="alumno@inacap.cl",password="ClaveSegura-123!",nombre="Alumno")
    target=User.objects.create_user(email="otro@inacap.cl",password="ClaveSegura-123!",nombre="Otro",bloqueada=True)
    with pytest.raises(PermissionError):
        desbloquear_cuenta(actor=student,usuario_id=target.pk,motivo="No autorizado")
