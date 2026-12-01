from django.urls import path
from .views import inicio,csv_prestamos
app_name="reportes"
urlpatterns=[path("",inicio,name="inicio"),path("prestamos.csv",csv_prestamos,name="csv_prestamos")]
