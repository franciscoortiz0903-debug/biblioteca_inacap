from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Autor", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("nombre", models.CharField(max_length=180, unique=True))]),
        migrations.CreateModel(name="Categoria", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("nombre", models.CharField(max_length=100, unique=True)), ("descripcion", models.TextField(blank=True))]),
        migrations.CreateModel(name="Material", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("titulo", models.CharField(db_index=True, max_length=250)),
            ("isbn", models.CharField(blank=True, max_length=20, null=True, unique=True)),
            ("editorial", models.CharField(blank=True, max_length=150)),
            ("anio_publicacion", models.PositiveSmallIntegerField(blank=True, null=True)),
            ("materia", models.CharField(blank=True, db_index=True, max_length=120)),
            ("descripcion", models.TextField(blank=True)),
            ("activo", models.BooleanField(db_index=True, default=True)),
            ("creado_en", models.DateTimeField(auto_now_add=True)),
            ("actualizado_en", models.DateTimeField(auto_now=True)),
            ("autores", models.ManyToManyField(blank=True, related_name="materiales", to="catalogo.autor")),
            ("categoria", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to="catalogo.categoria")),
        ]),
        migrations.CreateModel(name="Ejemplar", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("identificador", models.CharField(max_length=30, unique=True)),
            ("codigo_barras", models.CharField(max_length=80, unique=True)),
            ("ubicacion", models.CharField(blank=True, max_length=120)),
            ("estado", models.CharField(choices=[("DISPONIBLE", "Disponible"), ("PRESTADO", "Prestado"), ("RESERVADO", "Reservado"), ("EN_REPARACION", "En reparación"), ("DADO_DE_BAJA", "Dado de baja")], db_index=True, default="DISPONIBLE", max_length=20)),
            ("motivo_baja", models.TextField(blank=True)),
            ("creado_en", models.DateTimeField(auto_now_add=True)),
            ("baja_por", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="ejemplares_dados_baja", to=settings.AUTH_USER_MODEL)),
            ("material", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="ejemplares", to="catalogo.material")),
        ]),
    ]
