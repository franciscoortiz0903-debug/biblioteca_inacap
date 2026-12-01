from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name="EventoAuditoria", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("accion", models.CharField(db_index=True, max_length=100)),
        ("entidad", models.CharField(blank=True, max_length=100)),
        ("objeto_id", models.CharField(blank=True, max_length=80)),
        ("resultado", models.CharField(default="EXITO", max_length=20)),
        ("motivo", models.TextField(blank=True)),
        ("metadata", models.JSONField(blank=True, default=dict)),
        ("ip_origen", models.GenericIPAddressField(blank=True, null=True)),
        ("creado_en", models.DateTimeField(auto_now_add=True, db_index=True)),
        ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="eventos_auditoria", to=settings.AUTH_USER_MODEL)),
    ], options={"ordering": ["-creado_en"], "verbose_name": "Evento de auditoría", "verbose_name_plural": "Eventos de auditoría"})]
