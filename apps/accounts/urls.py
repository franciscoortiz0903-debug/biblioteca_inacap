from django.urls import path
from . import views
app_name = "accounts"
urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("recuperar/", views.recuperar_view, name="recuperar"),
    path("restablecer/<uidb64>/<token>/", views.restablecer_view, name="restablecer"),
    path("usuarios/", views.usuarios_view, name="usuarios"),
    path("usuarios/<int:pk>/desbloquear/", views.desbloquear_view, name="desbloquear"),
]
