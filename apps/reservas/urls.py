from django.urls import path
from . import views
app_name="reservas"
urlpatterns=[path("",views.lista,name="lista"),path("crear/<int:material_id>/",views.crear,name="crear"),path("<int:pk>/cancelar/",views.cancelar,name="cancelar")]
