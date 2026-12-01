from .models import Notificacion
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction
import logging

logger = logging.getLogger(__name__)

def _enviar_correo(asunto, mensaje, destinatario, usuario_id):
    # Se ejecuta tras el commit. Si falla, se registra sin correo ni contenido;
    # la notificación interna ya quedó guardada.
    try:
        send_mail(asunto, mensaje, settings.DEFAULT_FROM_EMAIL, [destinatario], fail_silently=False)
    except Exception as exc:
        logger.warning("No se pudo enviar el correo de notificación (usuario_id=%s, error=%s)", usuario_id, type(exc).__name__)

def crear_notificacion(*,usuario,tipo,asunto,mensaje,clave_evento,enviar_correo=True):
    obj,created=Notificacion.objects.get_or_create(clave_evento=clave_evento,defaults={"usuario":usuario,"tipo":tipo,"asunto":asunto,"mensaje":mensaje})
    if created and enviar_correo and usuario.email:
        transaction.on_commit(lambda: _enviar_correo(asunto, mensaje, usuario.email, usuario.pk))
    return obj
