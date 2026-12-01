from django.db import transaction
from django.db.models import Q
from apps.auditoria.services import registrar_evento
from .models import Material, Ejemplar

def buscar_materiales(termino=""):
    qs = Material.objects.filter(activo=True).prefetch_related("autores","ejemplares")
    if termino:
        qs = qs.filter(Q(titulo__icontains=termino) | Q(isbn__icontains=termino) |
                       Q(materia__icontains=termino) | Q(autores__nombre__icontains=termino)).distinct()
    return qs

def gestionar_baja_ejemplar(*, actor, ejemplar_id, motivo):
    if not actor.tiene_rol("BIBLIOTECARIO","ADMINISTRADOR"): raise PermissionError
    if not motivo.strip(): raise ValueError("Debe indicar el motivo de baja.")
    with transaction.atomic():
        e = Ejemplar.objects.select_for_update().get(pk=ejemplar_id)
        if e.estado in (Ejemplar.Estado.PRESTADO, Ejemplar.Estado.RESERVADO):
            raise ValueError("No se puede dar de baja un ejemplar prestado o reservado.")
        e.estado = Ejemplar.Estado.DADO_DE_BAJA; e.motivo_baja = motivo; e.baja_por = actor
        e.save(update_fields=["estado","motivo_baja","baja_por"])
        registrar_evento(actor=actor, accion="EJEMPLAR_DADO_DE_BAJA", entidad="Ejemplar", objeto_id=e.pk, motivo=motivo)
        return e
