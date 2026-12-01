from django.contrib import admin
from .models import Reserva


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ("material", "estudiante", "estado", "solicitada_en", "vence_en")
    readonly_fields = ("solicitada_en", "disponible_desde", "vence_en")

    # Las reservas se crean, cancelan y convierten solo por la app.
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
