from django.contrib import admin
from .models import ParametroBiblioteca
@admin.register(ParametroBiblioteca)
class ParametroAdmin(admin.ModelAdmin):
    def has_add_permission(self,request): return request.user.is_superuser and not ParametroBiblioteca.objects.exists()
