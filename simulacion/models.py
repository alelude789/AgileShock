from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


ROL_ESTUDIANTE = "estudiante"
ROL_INVESTIGADOR = "investigador"

ROLES = (
    (ROL_ESTUDIANTE, "Estudiante"),
    (ROL_INVESTIGADOR, "Investigador"),
)

ESTADO_EN_CURSO = "En curso"
ESTADO_FINALIZADA = "Finalizada"

ESTADOS_PARTIDA = (
    (ESTADO_EN_CURSO, "En curso"),
    (ESTADO_FINALIZADA, "Finalizada"),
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


class EscenarioRiesgo(models.Model):
    """Escenario de riesgo ágil evaluado bajo ISO/IEC/IEEE 31010."""

    titulo = models.CharField("título", max_length=200)
    normaReferencia = models.CharField("norma de referencia", max_length=150)
    probabilidad = models.IntegerField("probabilidad")
    impacto = models.IntegerField("impacto")
    investigador = models.ForeignKey(
        Investigador,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="escenarios",
        verbose_name="investigador",
    )

    class Meta:
        verbose_name = "escenario de riesgo"
        verbose_name_plural = "escenarios de riesgo"
        ordering = ("titulo",)

    def __str__(self):
        return self.titulo

    def calcularSeveridad(self):
        """Severidad del escenario según ``probabilidad * impacto``."""
        return self.probabilidad * self.impacto


class PartidaSimulacion(models.Model):
    """Partida jugada por un estudiante sobre uno o más escenarios.

    La partida contiene por composición sus ``DecisionMitigacion``: al
    eliminarla, sus decisiones se eliminan en cascada.
    """

    estudiante = models.ForeignKey(
        Estudiante,
        on_delete=models.CASCADE,
        related_name="partidas",
        verbose_name="estudiante",
    )
    investigador = models.ForeignKey(
        Investigador,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="partidas",
        verbose_name="investigador",
    )
    escenarios = models.ManyToManyField(
        EscenarioRiesgo,
        related_name="partidas",
        blank=True,
        verbose_name="escenarios",
    )
    fechaEjecucion = models.DateTimeField(
        "fecha de ejecución",
        default=timezone.now,
    )
    puntajeObtenido = models.FloatField("puntaje obtenido", default=0.0)
    estado = models.CharField(
        "estado",
        max_length=20,
        choices=ESTADOS_PARTIDA,
        default=ESTADO_EN_CURSO,
    )

    class Meta:
        verbose_name = "partida de simulación"
        verbose_name_plural = "partidas de simulación"
        ordering = ("-fechaEjecucion",)

    def __str__(self):
        return f"Partida {self.pk or 'nueva'} - {self.estudiante}"

    def finalizarPartida(self):
        """Marca la partida como finalizada.

        La suma de puntajes y la acumulación en el estudiante se implementan
        en ``services.py`` durante T-03.
        """
        self.estado = ESTADO_FINALIZADA
        self.save(update_fields=["estado"])
        return self.estado


class DecisionMitigacion(models.Model):
    """Opción de mitigación o decisión aplicada dentro de una partida.

    Una ``DecisionMitigacion`` puede poblar el catálogo de opciones de un
    escenario (``partida`` nula) o quedar asociada por composición a una
    ``PartidaSimulacion`` cuando el estudiante la aplica.
    """

    partida = models.ForeignKey(
        PartidaSimulacion,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="decisiones",
        verbose_name="partida",
    )
    escenario = models.ForeignKey(
        EscenarioRiesgo,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="opciones_mitigacion",
        verbose_name="escenario",
    )
    descripcionAccion = models.CharField("descripción de la acción", max_length=255)
    reduccionRiesgo = models.FloatField("reducción de riesgo", default=0.0)
    esOptima = models.BooleanField("es óptima", default=False)

    class Meta:
        verbose_name = "decisión de mitigación"
        verbose_name_plural = "decisiones de mitigación"
        ordering = ("id",)

    def __str__(self):
        return self.descripcionAccion

    def aplicarMitigacion(self):
        """Persiste la decisión si es nueva y devuelve su reducción.

        El cálculo de puntos y la actualización de la partida se realizan en
        ``services.py`` durante T-03.
        """
        if self.pk is None:
            self.save()
        return self.reduccionRiesgo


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
