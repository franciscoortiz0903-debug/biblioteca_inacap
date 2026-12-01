from django.db import transaction
from .models import ParametroBiblioteca
from apps.auditoria.services import registrar_evento
def obtener_parametros():
    obj, _ = ParametroBiblioteca.objects.get_or_create(pk=1)
    return obj
@transaction.atomic
def actualizar_parametros(*, actor, **values):
    if not actor.tiene_rol("ADMINISTRADOR"): raise PermissionError
    obj = ParametroBiblioteca.objects.select_for_update().get_or_create(pk=1)[0]
    anteriores = {k:getattr(obj,k) for k in values}
    for key,value in values.items(): setattr(obj,key,value)
    obj.actualizado_por=actor; obj.save()
    registrar_evento(actor=actor,accion="PARAMETROS_ACTUALIZADOS",entidad="ParametroBiblioteca",objeto_id=obj.pk,metadata={"antes":anteriores,"despues":values})
    return obj
