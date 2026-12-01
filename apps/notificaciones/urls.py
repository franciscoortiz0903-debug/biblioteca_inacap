from django.urls import path
from .views import lista
app_name="notificaciones"
urlpatterns=[path("",lista,name="lista")]
