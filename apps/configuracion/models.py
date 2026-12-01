from django.conf import settings
from django.db import models
class ParametroBiblioteca(models.Model):
    dias_prestamo = models.PositiveSmallIntegerField(default=14)
    max_prestamos = models.PositiveSmallIntegerField(default=3)
    max_renovaciones = models.PositiveSmallIntegerField(default=1)
    dias_reserva = models.PositiveSmallIntegerField(default=2)
    valor_multa_diaria = models.PositiveIntegerField(default=500)
    dias_atencion_cerrada = models.CharField(max_length=30, blank=True, help_text="Días de cierre separados por coma, formato YYYY-MM-DD.")
    actualizado_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    actualizado_en = models.DateTimeField(auto_now=True)
    class Meta: verbose_name = "Parámetros de biblioteca"
    def __str__(self): return "Configuración de biblioteca"
