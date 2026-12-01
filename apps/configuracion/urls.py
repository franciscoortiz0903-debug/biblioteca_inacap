from django.urls import path
from .views import configuracion_view
app_name="configuracion"
urlpatterns=[path("",configuracion_view,name="inicio")]
