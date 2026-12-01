from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name="ParametroBiblioteca", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("dias_prestamo", models.PositiveSmallIntegerField(default=14)),
        ("max_prestamos", models.PositiveSmallIntegerField(default=3)),
        ("max_renovaciones", models.PositiveSmallIntegerField(default=1)),
        ("dias_reserva", models.PositiveSmallIntegerField(default=2)),
        ("valor_multa_diaria", models.PositiveIntegerField(default=500)),
        ("dias_atencion_cerrada", models.CharField(blank=True, help_text="Días de cierre separados por coma, formato YYYY-MM-DD.", max_length=30)),
        ("actualizado_en", models.DateTimeField(auto_now=True)),
        ("actualizado_por", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
    ], options={"verbose_name": "Parámetros de biblioteca"})]
