from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    ordering = ("email",)
    list_display = ("email","nombre","rol","is_active","bloqueada")
    list_filter = ("rol","is_active","bloqueada")
    fieldsets = (
        (None, {"fields": ("email","password")}),
        ("Identidad", {"fields": ("nombre","rol","rut_cifrado","matricula","codigo_empleado")}),
        ("Seguridad", {"fields": ("intentos_fallidos","bloqueada","bloqueada_en","desbloqueada_en")}),
        ("Permisos", {"fields": ("is_active","is_staff","is_superuser","groups","user_permissions")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("email","nombre","rol","password1","password2")}),)
    search_fields = ("email","nombre")
    readonly_fields = ("intentos_fallidos","bloqueada","bloqueada_en","desbloqueada_en","rut_cifrado")

    # El desbloqueo se hace por la app (auditado); los usuarios se desactivan, no se borran.
    def has_delete_permission(self, request, obj=None):
        return False

