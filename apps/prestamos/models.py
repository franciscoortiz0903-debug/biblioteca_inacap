from django.conf import settings
from django.db import models
from django.db.models import Q
from apps.catalogo.models import Ejemplar
class Prestamo(models.Model):
    class Estado(models.TextChoices):
        ACTIVO="ACTIVO","Activo"
        ATRASADO="ATRASADO","Atrasado"
        DEVUELTO="DEVUELTO","Devuelto"
        RESUELTO_POR_PERDIDA="RESUELTO_POR_PERDIDA","Resuelto por pérdida"
    estudiante=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="prestamos")
    ejemplar=models.ForeignKey(Ejemplar,on_delete=models.PROTECT,related_name="prestamos")
    registrado_por=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="prestamos_registrados")
    estado=models.CharField(max_length=30,choices=Estado.choices,default=Estado.ACTIVO,db_index=True)
    fecha_prestamo=models.DateTimeField(auto_now_add=True)
    fecha_vencimiento=models.DateField(db_index=True)
    fecha_devolucion=models.DateTimeField(null=True,blank=True)
    renovaciones=models.PositiveSmallIntegerField(default=0)
    dias_prestamo_historico=models.PositiveSmallIntegerField(default=14)
    valor_multa_diaria_historico=models.PositiveIntegerField(default=500)
    class Meta:
        ordering=["-fecha_prestamo"]
        constraints=[models.UniqueConstraint(fields=["ejemplar"],condition=Q(estado__in=["ACTIVO","ATRASADO"]),name="un_prestamo_abierto_por_ejemplar")]
