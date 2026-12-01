from .models import EventoAuditoria

def registrar_evento(*, actor=None, accion, entidad="", objeto_id="", resultado="EXITO", motivo="", metadata=None, ip_origen=None):
    # Nunca enviar contraseñas, tokens, cookies, claves ni RUT en metadata.
    return EventoAuditoria.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        accion=accion, entidad=entidad, objeto_id=str(objeto_id or ""),
        resultado=resultado, motivo=motivo, metadata=metadata or {}, ip_origen=ip_origen,
    )
