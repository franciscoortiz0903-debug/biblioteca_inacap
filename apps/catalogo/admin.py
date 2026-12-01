from django.contrib import admin
from .models import Autor, Categoria, Material, Ejemplar

admin.site.register([Autor, Categoria, Material])


@admin.register(Ejemplar)
class EjemplarAdmin(admin.ModelAdmin):
    # El estado lo cambian préstamos, devoluciones y bajas desde la app.
    def get_readonly_fields(self, request, obj=None):
        base = ("motivo_baja", "baja_por")
        return base + ("estado",) if obj else base

    def has_delete_permission(self, request, obj=None):
        return False
