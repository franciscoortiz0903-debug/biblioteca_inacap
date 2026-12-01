from django.contrib import admin
from .models import EventoAuditoria
@admin.register(EventoAuditoria)
class EventoAuditoriaAdmin(admin.ModelAdmin):
    list_display = ("creado_en","actor","accion","entidad","objeto_id","resultado")
    list_filter = ("accion","resultado","creado_en")
    search_fields = ("accion","entidad","objeto_id","motivo")
    readonly_fields = [f.name for f in EventoAuditoria._meta.fields]
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False
