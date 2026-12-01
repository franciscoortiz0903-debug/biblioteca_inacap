from django.conf import settings
from django.db import models
class Notificacion(models.Model):
    usuario=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="notificaciones")
    tipo=models.CharField(max_length=40)
    asunto=models.CharField(max_length=180)
    mensaje=models.TextField()
    clave_evento=models.CharField(max_length=160,unique=True)
    leida_en=models.DateTimeField(null=True,blank=True)
    creada_en=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=["-creada_en"]
