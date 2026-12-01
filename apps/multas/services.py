from datetime import date
from django.db import transaction
from django.utils import timezone
from apps.auditoria.services import registrar_evento
from .models import Multa,PagoMulta

@transaction.atomic
def generar_multa_por_atraso(prestamo):
    dias=max((timezone.localdate()-prestamo.fecha_vencimiento).days,0)
    if dias<=0: return None
    monto=dias*prestamo.valor_multa_diaria_historico
    multa,created=Multa.objects.get_or_create(prestamo=prestamo,concepto="ATRASO",defaults={"estudiante":prestamo.estudiante,"monto":monto})
    if not created and multa.estado==Multa.Estado.PENDIENTE and multa.monto!=monto:
        multa.monto=monto; multa.save(update_fields=["monto"])
    return multa

@transaction.atomic
def registrar_pago(*,actor,multa_id,monto=None,referencia=""):
    if not actor.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): raise PermissionError("Solo personal autorizado puede registrar pagos.")
    multa=Multa.objects.select_for_update().get(pk=multa_id)
    if multa.estado!=Multa.Estado.PENDIENTE: raise ValueError("La multa ya fue resuelta.")
    if monto is not None and int(monto)!=multa.monto: raise ValueError("El monto debe coincidir con la deuda calculada por el sistema.")
    pago=PagoMulta.objects.create(multa=multa,registrado_por=actor,monto=multa.monto,referencia=referencia)
    multa.estado=Multa.Estado.PAGADA; multa.save(update_fields=["estado"])
    registrar_evento(actor=actor,accion="MULTA_PAGADA",entidad="Multa",objeto_id=multa.pk,metadata={"monto":multa.monto})
    return pago
