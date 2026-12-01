from django.contrib import admin
from .models import Prestamo


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = ("estudiante", "ejemplar", "estado", "fecha_prestamo", "fecha_vencimiento")
    readonly_fields = ("fecha_prestamo", "fecha_devolucion", "registrado_por",
                       "dias_prestamo_historico", "valor_multa_diaria_historico")

    # Los préstamos solo se crean, devuelven y renuevan por la app,
    # que aplica las reglas de negocio. El admin es solo para consulta.
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
