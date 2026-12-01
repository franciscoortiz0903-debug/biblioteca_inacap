from django.urls import path
from . import views
app_name="catalogo"
urlpatterns=[path("",views.lista_materiales,name="lista"),path("crear/",views.crear_material,name="crear"),path("ejemplares/crear/",views.crear_ejemplar,name="crear_ejemplar"),path("ejemplares/<int:pk>/baja/",views.dar_baja,name="baja")]
