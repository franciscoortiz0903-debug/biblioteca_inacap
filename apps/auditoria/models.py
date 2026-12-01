from django.conf import settings
from django.db import models

class EventoAuditoria(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="eventos_auditoria")
    accion = models.CharField(max_length=100, db_index=True)
    entidad = models.CharField(max_length=100, blank=True)
    objeto_id = models.CharField(max_length=80, blank=True)
    resultado = models.CharField(max_length=20, default="EXITO")
    motivo = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    ip_origen = models.GenericIPAddressField(null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-creado_en"]
        verbose_name = "Evento de auditoría"
        verbose_name_plural = "Eventos de auditoría"

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Los eventos de auditoría son inmutables.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Los eventos de auditoría no se pueden eliminar.")
