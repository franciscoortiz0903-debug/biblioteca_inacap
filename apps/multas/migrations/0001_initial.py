from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL), ("prestamos", "0001_initial")]
    operations = [
        migrations.CreateModel(name="Multa", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("concepto", models.CharField(max_length=180)),
            ("monto", models.PositiveIntegerField()),
            ("estado", models.CharField(choices=[("PENDIENTE", "Pendiente"), ("PAGADA", "Pagada"), ("ANULADA", "Anulada"), ("RESUELTA", "Resuelta")], db_index=True, default="PENDIENTE", max_length=20)),
            ("creada_en", models.DateTimeField(auto_now_add=True)),
            ("estudiante", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="multas", to=settings.AUTH_USER_MODEL)),
            ("prestamo", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="multas", to="prestamos.prestamo")),
        ], options={"constraints": [models.UniqueConstraint(fields=("prestamo", "concepto"), name="multa_unica_por_prestamo_concepto")]}),
        migrations.CreateModel(name="PagoMulta", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("monto", models.PositiveIntegerField()),
            ("referencia", models.CharField(blank=True, max_length=100)),
            ("creado_en", models.DateTimeField(auto_now_add=True)),
            ("multa", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="pagos", to="multas.multa")),
            ("registrado_por", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
        ]),
    ]
