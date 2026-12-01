from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone

class UserManager(BaseUserManager):
    use_in_migrations = True
    def _create_user(self, email, password, **extra):
        if not email: raise ValueError("El correo es obligatorio.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, username=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user
    def create_user(self, email, password=None, **extra):
        extra.setdefault("is_staff", False); extra.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra)
    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True); extra.setdefault("is_superuser", True)
        extra.setdefault("rol", User.Rol.ADMINISTRADOR)
        return self._create_user(email, password, **extra)

class User(AbstractUser):
    class Rol(models.TextChoices):
        ESTUDIANTE = "ESTUDIANTE", "Estudiante"
        BIBLIOTECARIO = "BIBLIOTECARIO", "Bibliotecario"
        ADMINISTRADOR = "ADMINISTRADOR", "Administrador"
    username = models.CharField(max_length=254, unique=True, blank=True)
    email = models.EmailField(unique=True)
    rol = models.CharField(max_length=20, choices=Rol.choices, default=Rol.ESTUDIANTE, db_index=True)
    nombre = models.CharField(max_length=120)
    rut_cifrado = models.TextField(blank=True)
    rut_hash = models.CharField(max_length=64, unique=True, null=True, blank=True)
    matricula = models.CharField(max_length=40, unique=True, null=True, blank=True)
    codigo_empleado = models.CharField(max_length=40, unique=True, null=True, blank=True)
    intentos_fallidos = models.PositiveSmallIntegerField(default=0)
    bloqueada = models.BooleanField(default=False, db_index=True)
    bloqueada_en = models.DateTimeField(null=True, blank=True)
    desbloqueada_en = models.DateTimeField(null=True, blank=True)
    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nombre"]
    class Meta:
        ordering = ["nombre","email"]
    def save(self, *args, **kwargs):
        self.email = self.email.lower().strip()
        self.username = self.email
        super().save(*args, **kwargs)
    @property
    def perfil(self): return self.get_rol_display()
    def tiene_rol(self, *roles):
        if not self.is_authenticated: return False
        if self.rol in roles: return True
        # El superusuario actúa como personal; nunca como Estudiante.
        return self.is_superuser and any(r != self.Rol.ESTUDIANTE for r in roles)
    def __str__(self): return f"{self.nombre} ({self.email})"
