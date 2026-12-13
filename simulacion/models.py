from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models


ROL_ESTUDIANTE = "estudiante"
ROL_INVESTIGADOR = "investigador"

ROLES = (
    (ROL_ESTUDIANTE, "Estudiante"),
    (ROL_INVESTIGADOR, "Investigador"),
)


class UsuarioManager(BaseUserManager):
    """Gestor de usuarios que utiliza el correo electrónico como identificador."""

    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("El correo electrónico es obligatorio.")
        email = self.normalize_email(email).lower()
        usuario = self.model(email=email, **extra_fields)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("El superusuario debe tener is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("El superusuario debe tener is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class Usuario(AbstractUser):
    """Cuenta de acceso de AgileShock.

    El rol no se almacena aquí: se deriva del perfil ``Estudiante`` o
    ``Investigador`` asociado mediante ``OneToOneField``.
    """

    username = None
    email = models.EmailField("correo electrónico", unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UsuarioManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def __str__(self):
        return self.email


class Estudiante(models.Model):
    """Perfil del participante que juega las partidas de simulación."""

    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        related_name="estudiante",
        verbose_name="usuario",
    )
    nombre = models.CharField("nombre", max_length=150)
    puntajeAcumulado = models.FloatField("puntaje acumulado", default=0.0)

    class Meta:
        verbose_name = "estudiante"
        verbose_name_plural = "estudiantes"

    def __str__(self):
        return self.nombre


class Investigador(models.Model):
    """Perfil del usuario que configura escenarios y revisa partidas."""

    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.CASCADE,
        related_name="investigador",
        verbose_name="usuario",
    )
    nombre = models.CharField("nombre", max_length=150)
    grupoExperimental = models.CharField("grupo experimental", max_length=150)

    class Meta:
        verbose_name = "investigador"
        verbose_name_plural = "investigadores"

    def __str__(self):
        return self.nombre


def es_estudiante(usuario):
    """Devuelve True si el usuario autenticado tiene perfil de Estudiante."""
    return getattr(usuario, "is_authenticated", False) and hasattr(
        usuario, "estudiante"
    )


def es_investigador(usuario):
    """Devuelve True si el usuario autenticado tiene perfil de Investigador."""
    return getattr(usuario, "is_authenticated", False) and hasattr(
        usuario, "investigador"
    )
