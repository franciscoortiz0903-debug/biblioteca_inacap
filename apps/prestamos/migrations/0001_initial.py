from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from django.db.models import Q

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL), ("catalogo", "0001_initial")]
    operations = [migrations.CreateModel(name="Prestamo", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("estado", models.CharField(choices=[("ACTIVO", "Activo"), ("ATRASADO", "Atrasado"), ("DEVUELTO", "Devuelto"), ("RESUELTO_POR_PERDIDA", "Resuelto por pérdida")], db_index=True, default="ACTIVO", max_length=30)),
        ("fecha_prestamo", models.DateTimeField(auto_now_add=True)),
        ("fecha_vencimiento", models.DateField(db_index=True)),
        ("fecha_devolucion", models.DateTimeField(blank=True, null=True)),
        ("renovaciones", models.PositiveSmallIntegerField(default=0)),
        ("dias_prestamo_historico", models.PositiveSmallIntegerField(default=14)),
        ("valor_multa_diaria_historico", models.PositiveIntegerField(default=500)),
        ("ejemplar", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="prestamos", to="catalogo.ejemplar")),
        ("estudiante", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="prestamos", to=settings.AUTH_USER_MODEL)),
        ("registrado_por", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="prestamos_registrados", to=settings.AUTH_USER_MODEL)),
    ], options={"ordering": ["-fecha_prestamo"]}), migrations.AddConstraint(model_name="prestamo", constraint=models.UniqueConstraint(condition=Q(("estado__in", ["ACTIVO", "ATRASADO"])), fields=("ejemplar",), name="un_prestamo_abierto_por_ejemplar"))]
