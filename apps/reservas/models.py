from django.conf import settings
from django.db import models
from django.db.models import Q
from apps.catalogo.models import Material,Ejemplar
class Reserva(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE="PENDIENTE","Pendiente"
        DISPONIBLE="DISPONIBLE","Disponible para retiro"
        CONVERTIDA="CONVERTIDA","Convertida en préstamo"
        CANCELADA="CANCELADA","Cancelada"
        VENCIDA="VENCIDA","Vencida"
    estudiante=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="reservas")
    material=models.ForeignKey(Material,on_delete=models.PROTECT,related_name="reservas")
    ejemplar=models.ForeignKey(Ejemplar,null=True,blank=True,on_delete=models.PROTECT,related_name="reservas")
    estado=models.CharField(max_length=20,choices=Estado.choices,default=Estado.PENDIENTE,db_index=True)
    solicitada_en=models.DateTimeField(auto_now_add=True,db_index=True)
    disponible_desde=models.DateTimeField(null=True,blank=True)
    vence_en=models.DateTimeField(null=True,blank=True)
    cancelada_en=models.DateTimeField(null=True,blank=True)
    class Meta:
        ordering=["solicitada_en","pk"]
        constraints=[models.UniqueConstraint(fields=["estudiante","material"],condition=Q(estado__in=["PENDIENTE","DISPONIBLE"]),name="reserva_activa_unica_estudiante_material")]
