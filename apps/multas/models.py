from django.conf import settings
from django.db import models
from apps.prestamos.models import Prestamo
class Multa(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE="PENDIENTE","Pendiente"
        PAGADA="PAGADA","Pagada"
        ANULADA="ANULADA","Anulada"
        RESUELTA="RESUELTA","Resuelta"
    estudiante=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="multas")
    prestamo=models.ForeignKey(Prestamo,on_delete=models.PROTECT,related_name="multas")
    concepto=models.CharField(max_length=180)
    monto=models.PositiveIntegerField()
    estado=models.CharField(max_length=20,choices=Estado.choices,default=Estado.PENDIENTE,db_index=True)
    creada_en=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["prestamo","concepto"],name="multa_unica_por_prestamo_concepto")]
class PagoMulta(models.Model):
    multa=models.ForeignKey(Multa,on_delete=models.PROTECT,related_name="pagos")
    registrado_por=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    monto=models.PositiveIntegerField()
    referencia=models.CharField(max_length=100,blank=True)
    creado_en=models.DateTimeField(auto_now_add=True)
