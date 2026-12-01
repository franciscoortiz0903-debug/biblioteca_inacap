from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
urlpatterns = [
    path("admin/", admin.site.urls),
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("cuentas/", include("apps.accounts.urls")),
    path("catalogo/", include("apps.catalogo.urls")),
    path("prestamos/", include("apps.prestamos.urls")),
    path("reservas/", include("apps.reservas.urls")),
    path("multas/", include("apps.multas.urls")),
    path("notificaciones/", include("apps.notificaciones.urls")),
    path("reportes/", include("apps.reportes.urls")),
    path("configuracion/", include("apps.configuracion.urls")),
]
