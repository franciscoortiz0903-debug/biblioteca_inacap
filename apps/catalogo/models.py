from django.conf import settings
from django.db import models
from django.db.models import Q

class Autor(models.Model):
    nombre = models.CharField(max_length=180, unique=True)
    def __str__(self): return self.nombre

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    def __str__(self): return self.nombre

class Material(models.Model):
    titulo = models.CharField(max_length=250, db_index=True)
    autores = models.ManyToManyField(Autor, related_name="materiales", blank=True)
    isbn = models.CharField(max_length=20, unique=True, null=True, blank=True)
    editorial = models.CharField(max_length=150, blank=True)
    anio_publicacion = models.PositiveSmallIntegerField(null=True, blank=True)
    categoria = models.ForeignKey(Categoria, null=True, blank=True, on_delete=models.SET_NULL)
    materia = models.CharField(max_length=120, blank=True, db_index=True)
    descripcion = models.TextField(blank=True)
    activo = models.BooleanField(default=True, db_index=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    def __str__(self): return self.titulo
    @property
    def cantidad_total(self): return self.ejemplares.exclude(estado=Ejemplar.Estado.DADO_DE_BAJA).count()
    @property
    def cantidad_disponible(self): return self.ejemplares.filter(estado=Ejemplar.Estado.DISPONIBLE).count()

class Ejemplar(models.Model):
    class Estado(models.TextChoices):
        DISPONIBLE = "DISPONIBLE", "Disponible"
        PRESTADO = "PRESTADO", "Prestado"
        RESERVADO = "RESERVADO", "Reservado"
        EN_REPARACION = "EN_REPARACION", "En reparación"
        DADO_DE_BAJA = "DADO_DE_BAJA", "Dado de baja"
    identificador = models.CharField(max_length=30, unique=True)
    codigo_barras = models.CharField(max_length=80, unique=True)
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name="ejemplares")
    ubicacion = models.CharField(max_length=120, blank=True)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.DISPONIBLE, db_index=True)
    motivo_baja = models.TextField(blank=True)
    baja_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="ejemplares_dados_baja")
    creado_en = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.identificador} — {self.material.titulo}"
