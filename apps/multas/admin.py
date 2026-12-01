from django.contrib import admin
from .models import Multa, PagoMulta


class SoloLecturaAdmin(admin.ModelAdmin):
    # Multas y pagos se generan y registran solo por la app (montos validados).
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register([Multa, PagoMulta], SoloLecturaAdmin)
