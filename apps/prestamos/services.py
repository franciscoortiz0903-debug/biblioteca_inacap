from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from apps.accounts.models import User
from apps.catalogo.models import Ejemplar
from apps.configuracion.services import obtener_parametros
from apps.auditoria.services import registrar_evento
from apps.notificaciones.services import crear_notificacion
from apps.reservas.services import asignar_siguiente_reserva
from apps.reservas.models import Reserva
from .models import Prestamo

def _vencimiento(desde, dias, cerrados=""):
    fecha=desde+timedelta(days=dias)
    cierre={x.strip() for x in cerrados.split(",") if x.strip()}
    while fecha.weekday() in (5,6) or fecha.isoformat() in cierre:
        fecha += timedelta(days=1)
    return fecha

@transaction.atomic
def crear_prestamo(*,actor,estudiante_id,ejemplar_id,reserva_id=None):
    if not actor.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): raise PermissionError("Solo un Bibliotecario puede registrar préstamos.")
    estudiante=User.objects.select_for_update().get(pk=estudiante_id)
    ejemplar=Ejemplar.objects.select_for_update().select_related("material").get(pk=ejemplar_id)
    if estudiante.rol!=User.Rol.ESTUDIANTE or not estudiante.is_active: raise ValueError("El estudiante debe existir y tener su cuenta activa.")
    if Prestamo.objects.filter(estudiante=estudiante,ejemplar__material_id=ejemplar.material_id,estado__in=[Prestamo.Estado.ACTIVO,Prestamo.Estado.ATRASADO]).exists(): raise ValueError("El estudiante ya tiene un préstamo abierto de este material.")
    cfg=obtener_parametros()
    abiertos=Prestamo.objects.filter(estudiante=estudiante,estado__in=[Prestamo.Estado.ACTIVO,Prestamo.Estado.ATRASADO])
    if abiertos.count()>=cfg.max_prestamos: raise ValueError("El estudiante alcanzó el máximo de préstamos simultáneos.")
    if abiertos.filter(fecha_vencimiento__lt=timezone.localdate()).exists(): raise ValueError("El estudiante tiene préstamos atrasados sin resolver.")
    from apps.multas.models import Multa
    if Multa.objects.filter(estudiante=estudiante,estado=Multa.Estado.PENDIENTE).exists(): raise ValueError("El estudiante tiene multas pendientes de pago.")
    if reserva_id:
        reserva = Reserva.objects.select_for_update().get(
            pk=reserva_id,
            estudiante=estudiante,
            ejemplar=ejemplar,
            estado=Reserva.Estado.DISPONIBLE,
        )

        if reserva.vence_en is None or reserva.vence_en <= timezone.now():
            raise ValueError(
                "La reserva está vencida y ya no puede convertirse en préstamo."
            )

        if ejemplar.estado != Ejemplar.Estado.RESERVADO:
            raise ValueError(
                "El ejemplar ya no está reservado para esta operación."
            )

        ejemplar.estado = Ejemplar.Estado.PRESTADO
        reserva.estado = Reserva.Estado.CONVERTIDA
        reserva.save(update_fields=["estado"])
    elif ejemplar.estado==Ejemplar.Estado.DISPONIBLE:
        ejemplar.estado=Ejemplar.Estado.PRESTADO
    else: raise ValueError("El ejemplar no está disponible para este estudiante.")
    ejemplar.save(update_fields=["estado"])
    prestamo=Prestamo.objects.create(estudiante=estudiante,ejemplar=ejemplar,registrado_por=actor,
        fecha_vencimiento=_vencimiento(timezone.localdate(),cfg.dias_prestamo,cfg.dias_atencion_cerrada),
        dias_prestamo_historico=cfg.dias_prestamo,valor_multa_diaria_historico=cfg.valor_multa_diaria)
    registrar_evento(actor=actor,accion="PRESTAMO_CREADO",entidad="Prestamo",objeto_id=prestamo.pk)
    crear_notificacion(usuario=estudiante,tipo="PRESTAMO",asunto="Préstamo registrado",mensaje=f"Vence el {prestamo.fecha_vencimiento}.",clave_evento=f"prestamo-{prestamo.pk}")
    return prestamo

@transaction.atomic
def devolver_prestamo(*,actor,prestamo_id,condicion="BUENA"):
    if not actor.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"):
        raise PermissionError

    if condicion not in {"BUENA", "REPARACION", "BAJA"}:
        raise ValueError("La condición de devolución no es válida.")

    p=Prestamo.objects.select_for_update().select_related("ejemplar","estudiante").get(pk=prestamo_id)
    if p.estado not in [Prestamo.Estado.ACTIVO,Prestamo.Estado.ATRASADO]: raise ValueError("El préstamo ya está cerrado.")
    p.fecha_devolucion=timezone.now(); p.estado=Prestamo.Estado.DEVUELTO; p.save(update_fields=["fecha_devolucion","estado"])
    e=Ejemplar.objects.select_for_update().get(pk=p.ejemplar_id)
    if condicion=="REPARACION": e.estado=Ejemplar.Estado.EN_REPARACION
    elif condicion=="BAJA": raise ValueError("Para dar de baja se debe resolver el caso y registrar motivo.")
    else:
        e.estado=Ejemplar.Estado.DISPONIBLE; e.save(update_fields=["estado"])
        asignar_siguiente_reserva(e.material_id,e.pk)
    if condicion=="REPARACION": e.save(update_fields=["estado"])
    registrar_evento(actor=actor,accion="DEVOLUCION_REGISTRADA",entidad="Prestamo",objeto_id=p.pk)
    crear_notificacion(usuario=p.estudiante,tipo="DEVOLUCION",asunto="Devolución registrada",mensaje=f"Se registró la devolución de {e.material.titulo}.",clave_evento=f"devolucion-{p.pk}")
    from apps.multas.services import generar_multa_por_atraso
    generar_multa_por_atraso(p)
    return p

@transaction.atomic
def renovar_prestamo(*,actor,prestamo_id):
    p=Prestamo.objects.select_for_update().select_related("ejemplar__material").get(pk=prestamo_id)
    if not (actor.tiene_rol("ESTUDIANTE") and actor.pk==p.estudiante_id): raise PermissionError
    if p.estado!=Prestamo.Estado.ACTIVO: raise ValueError("Solo se puede renovar un préstamo activo.")
    if p.fecha_vencimiento<timezone.localdate(): raise ValueError("No se puede renovar un préstamo atrasado.")
    cfg=obtener_parametros()
    if p.renovaciones>=cfg.max_renovaciones: raise ValueError("Se alcanzó el máximo de renovaciones.")
    if Reserva.objects.filter(material=p.ejemplar.material,estado__in=[Reserva.Estado.PENDIENTE,Reserva.Estado.DISPONIBLE]).exists():
        raise ValueError("No se puede renovar: existe una reserva activa del material.")
    p.fecha_vencimiento=_vencimiento(p.fecha_vencimiento,cfg.dias_prestamo,cfg.dias_atencion_cerrada); p.renovaciones+=1
    p.save(update_fields=["fecha_vencimiento","renovaciones"])
    registrar_evento(actor=actor,accion="PRESTAMO_RENOVADO",entidad="Prestamo",objeto_id=p.pk)
    return p

@transaction.atomic
def actualizar_atrasos():
    hoy=timezone.localdate()
    qs=Prestamo.objects.select_for_update().filter(estado=Prestamo.Estado.ACTIVO,fecha_vencimiento__lt=hoy)
    ids=list(qs.values_list("pk",flat=True)); qs.update(estado=Prestamo.Estado.ATRASADO)
    for p in Prestamo.objects.filter(pk__in=ids):
        from apps.multas.services import generar_multa_por_atraso
        generar_multa_por_atraso(p)
        crear_notificacion(usuario=p.estudiante,tipo="ATRASO",asunto="Préstamo atrasado",mensaje="Tienes un préstamo vencido.",clave_evento=f"atraso-{p.pk}")
    return len(ids)
