from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
from django.db.models import Q

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL), ("catalogo", "0001_initial")]
    operations = [migrations.CreateModel(name="Reserva", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("estado", models.CharField(choices=[("PENDIENTE", "Pendiente"), ("DISPONIBLE", "Disponible para retiro"), ("CONVERTIDA", "Convertida en préstamo"), ("CANCELADA", "Cancelada"), ("VENCIDA", "Vencida")], db_index=True, default="PENDIENTE", max_length=20)),
        ("solicitada_en", models.DateTimeField(auto_now_add=True, db_index=True)),
        ("disponible_desde", models.DateTimeField(blank=True, null=True)),
        ("vence_en", models.DateTimeField(blank=True, null=True)),
        ("cancelada_en", models.DateTimeField(blank=True, null=True)),
        ("ejemplar", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="reservas", to="catalogo.ejemplar")),
        ("estudiante", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="reservas", to=settings.AUTH_USER_MODEL)),
        ("material", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="reservas", to="catalogo.material")),
    ], options={"ordering": ["solicitada_en", "pk"]}), migrations.AddConstraint(model_name="reserva", constraint=models.UniqueConstraint(condition=Q(("estado__in", ["PENDIENTE", "DISPONIBLE"])), fields=("estudiante", "material"), name="reserva_activa_unica_estudiante_material"))]
