from django.contrib import admin
from .models import Notificacion
@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display=("usuario","tipo","asunto","creada_en","leida_en")
    readonly_fields=("usuario","tipo","asunto","mensaje","clave_evento","creada_en","leida_en")
    def has_add_permission(self,request): return False
    def has_change_permission(self,request,obj=None): return False
    def has_delete_permission(self,request,obj=None): return False
