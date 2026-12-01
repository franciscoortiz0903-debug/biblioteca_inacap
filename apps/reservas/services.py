from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from apps.catalogo.models import Ejemplar
from apps.configuracion.services import obtener_parametros
from apps.auditoria.services import registrar_evento
from apps.notificaciones.services import crear_notificacion
from .models import Reserva

@transaction.atomic
def crear_reserva(*,actor,material_id):
    if not actor.tiene_rol("ESTUDIANTE"): raise PermissionError
    if not actor.is_active: raise ValueError("La cuenta debe estar activa.")
    material_lock = __import__("apps.catalogo.models",fromlist=["Material"]).Material.objects.select_for_update().get(pk=material_id,activo=True)
    if material_lock.ejemplares.filter(estado=Ejemplar.Estado.DISPONIBLE).exists():
        raise ValueError("Hay ejemplares disponibles; debes solicitar el préstamo en biblioteca.")
    from apps.prestamos.models import Prestamo
    if Prestamo.objects.filter(estudiante=actor,ejemplar__material=material_lock,estado__in=["ACTIVO","ATRASADO"]).exists():
        raise ValueError("Ya tienes un préstamo abierto de este material.")
    if Reserva.objects.filter(estudiante=actor,material=material_lock,estado__in=["PENDIENTE","DISPONIBLE"]).exists():
        raise ValueError("Ya tienes una reserva activa de este material.")
    r=Reserva.objects.create(estudiante=actor,material=material_lock)
    registrar_evento(actor=actor,accion="RESERVA_CREADA",entidad="Reserva",objeto_id=r.pk)
    return r

@transaction.atomic
def asignar_siguiente_reserva(material_id, ejemplar_id):
    ejemplar=Ejemplar.objects.select_for_update().get(pk=ejemplar_id)
    if ejemplar.estado not in [Ejemplar.Estado.DISPONIBLE,Ejemplar.Estado.EN_REPARACION]:
        raise ValueError("El ejemplar no se puede asignar.")
    reserva=Reserva.objects.select_for_update().filter(material_id=material_id,estado=Reserva.Estado.PENDIENTE).order_by("solicitada_en","pk").first()
    if not reserva:
        ejemplar.estado=Ejemplar.Estado.DISPONIBLE; ejemplar.save(update_fields=["estado"]); return None
    cfg=obtener_parametros(); now=timezone.now()
    reserva.estado=Reserva.Estado.DISPONIBLE; reserva.ejemplar=ejemplar
    reserva.disponible_desde=now; reserva.vence_en=now+timedelta(days=cfg.dias_reserva); reserva.save()
    ejemplar.estado=Ejemplar.Estado.RESERVADO; ejemplar.save(update_fields=["estado"])
    crear_notificacion(usuario=reserva.estudiante,tipo="RESERVA_DISPONIBLE",asunto="Tu reserva está disponible",mensaje=f"Puedes retirar {reserva.material.titulo} hasta el {timezone.localtime(reserva.vence_en).strftime('%d-%m-%Y %H:%M')}.",clave_evento=f"reserva-disponible-{reserva.pk}")
    registrar_evento(accion="RESERVA_ASIGNADA_FIFO",entidad="Reserva",objeto_id=reserva.pk)
    return reserva

def _liberar_ejemplar(ejemplar):
    e=Ejemplar.objects.select_for_update().get(pk=ejemplar.pk)
    if e.estado==Ejemplar.Estado.RESERVADO:
        e.estado=Ejemplar.Estado.DISPONIBLE; e.save(update_fields=["estado"])

@transaction.atomic
def cancelar_reserva(*,actor,reserva_id):
    r=Reserva.objects.select_for_update().get(pk=reserva_id)
    if not (actor.tiene_rol("ESTUDIANTE") and r.estudiante_id==actor.pk) and not actor.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"):
        raise PermissionError
    if r.estado not in [Reserva.Estado.PENDIENTE,Reserva.Estado.DISPONIBLE]: raise ValueError("La reserva ya no se puede cancelar.")
    ejemplar=r.ejemplar
    r.estado=Reserva.Estado.CANCELADA; r.cancelada_en=timezone.now(); r.save(update_fields=["estado","cancelada_en"])
    if ejemplar:
        _liberar_ejemplar(ejemplar)
        asignar_siguiente_reserva(r.material_id,ejemplar.pk)
    registrar_evento(actor=actor,accion="RESERVA_CANCELADA",entidad="Reserva",objeto_id=r.pk)
    return r

@transaction.atomic
def vencer_reservas():
    now=timezone.now(); vencidas=list(Reserva.objects.select_for_update().filter(estado=Reserva.Estado.DISPONIBLE,vence_en__lt=now))
    for r in vencidas:
        ejemplar=r.ejemplar
        r.estado=Reserva.Estado.VENCIDA; r.save(update_fields=["estado"])
        if ejemplar:
            _liberar_ejemplar(ejemplar)
            asignar_siguiente_reserva(r.material_id,ejemplar.pk)
        registrar_evento(accion="RESERVA_VENCIDA",entidad="Reserva",objeto_id=r.pk)
    return len(vencidas)
