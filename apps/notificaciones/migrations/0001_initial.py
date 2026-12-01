from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [migrations.CreateModel(name="Notificacion", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("tipo", models.CharField(max_length=40)),
        ("asunto", models.CharField(max_length=180)),
        ("mensaje", models.TextField()),
        ("clave_evento", models.CharField(max_length=160, unique=True)),
        ("leida_en", models.DateTimeField(blank=True, null=True)),
        ("creada_en", models.DateTimeField(auto_now_add=True)),
        ("usuario", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="notificaciones", to=settings.AUTH_USER_MODEL)),
    ], options={"ordering": ["-creada_en"]})]
