from datetime import timedelta
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from apps.auditoria.services import registrar_evento
from .crypto import cifrar_rut, hash_rut

User = get_user_model()
MAX_INTENTOS = 3

def crear_usuario(*, actor, email, password, nombre, rol, rut=None, matricula=None, codigo_empleado=None, is_active=True):
    if not actor or not actor.tiene_rol(User.Rol.ADMINISTRADOR):
        raise PermissionError("Solo un Administrador puede crear cuentas.")
    if rol in (User.Rol.ADMINISTRADOR, User.Rol.BIBLIOTECARIO) and not actor.tiene_rol(User.Rol.ADMINISTRADOR):
        raise PermissionError("Permiso insuficiente.")
    data = dict(email=email, nombre=nombre, rol=rol, matricula=matricula or None,
                codigo_empleado=codigo_empleado or None, is_active=is_active)
    if rut:
        data["rut_cifrado"] = cifrar_rut(rut)
        data["rut_hash"] = hash_rut(rut)
    user = User.objects.create_user(password=password, **data)
    registrar_evento(actor=actor, accion="CUENTA_CREADA", entidad="User", objeto_id=user.pk)
    return user

@transaction.atomic
def registrar_fallo_login(email, ip=None):
    user = User.objects.select_for_update().filter(email=(email or "").lower().strip()).first()
    if not user:
        registrar_evento(accion="LOGIN_FALLIDO", entidad="Autenticacion", resultado="DENEGADO", ip_origen=ip)
        return
    if user.bloqueada:
        registrar_evento(accion="LOGIN_CUENTA_BLOQUEADA", entidad="User", objeto_id=user.pk, resultado="DENEGADO", ip_origen=ip)
        return
    registrar_evento(accion="LOGIN_FALLIDO", entidad="User", objeto_id=user.pk, resultado="DENEGADO", ip_origen=ip)
    user.intentos_fallidos += 1
    if user.intentos_fallidos >= MAX_INTENTOS:
        user.bloqueada = True
        user.bloqueada_en = timezone.now()
        registrar_evento(accion="CUENTA_BLOQUEADA", entidad="User", objeto_id=user.pk, resultado="DENEGADO", ip_origen=ip)
    user.save(update_fields=["intentos_fallidos","bloqueada","bloqueada_en"])

@transaction.atomic
def registrar_login_exitoso(user, ip=None):
    locked = User.objects.select_for_update().get(pk=user.pk)
    if locked.bloqueada or not locked.is_active:
        raise PermissionError("No se pudo iniciar sesión.")
    if locked.intentos_fallidos:
        locked.intentos_fallidos = 0
        locked.save(update_fields=["intentos_fallidos"])
    registrar_evento(actor=locked, accion="LOGIN_EXITOSO", entidad="User", objeto_id=locked.pk, ip_origen=ip)

@transaction.atomic
def desbloquear_cuenta(*, actor, usuario_id, motivo, ip=None):
    if not actor or not actor.tiene_rol(User.Rol.ADMINISTRADOR):
        raise PermissionError("Solo un Administrador puede desbloquear cuentas.")
    if not motivo or not motivo.strip(): raise ValueError("El motivo es obligatorio.")
    user = User.objects.select_for_update().get(pk=usuario_id)
    if not user.bloqueada: raise ValueError("La cuenta no está bloqueada.")
    user.bloqueada = False; user.intentos_fallidos = 0
    user.desbloqueada_en = timezone.now()
    user.save(update_fields=["bloqueada","intentos_fallidos","desbloqueada_en"])
    registrar_evento(actor=actor, accion="CUENTA_DESBLOQUEADA", entidad="User", objeto_id=user.pk, motivo=motivo, ip_origen=ip)
    return user

def solicitar_recuperacion(email):
    # Respuesta externa siempre genérica. Django genera token de un solo uso y PASSWORD_RESET_TIMEOUT=1800.
    user = User.objects.filter(email=(email or "").lower().strip(), is_active=True).first()
    if user:
        token = default_token_generator.make_token(user)
        from django.urls import reverse
        from django.core.mail import send_mail
        from django.contrib.sites.shortcuts import get_current_site
        # El token se entrega mediante el flujo de vista, nunca se registra en auditoría.
        return user, token
    return None, None

def cambiar_password_recuperacion(user, new_password):
    user.set_password(new_password)
    user.save(update_fields=["password"])
    # Deliberadamente NO se modifica user.bloqueada.
    registrar_evento(actor=user, accion="PASSWORD_RECUPERADA", entidad="User", objeto_id=user.pk)
