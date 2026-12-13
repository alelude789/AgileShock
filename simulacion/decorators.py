"""Guardas de acceso reutilizables por rol.

Se ofrecen como decoradores para vistas basadas en funciones y como mixins
para vistas basadas en clases. Todo acceso exige:

1. Sesión iniciada.
2. Perfil del rol requerido (``Estudiante`` o ``Investigador``).

La cuenta queda activa inmediatamente después del registro, por lo que no
existe una etapa de verificación por correo.
"""

from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from .models import ROL_ESTUDIANTE, ROL_INVESTIGADOR, es_estudiante, es_investigador


def _verificar_acceso(request, rol_requerido=None):
    """Devuelve una redirección, lanza PermissionDenied o retorna ``None``."""
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())

    if rol_requerido == ROL_ESTUDIANTE and not es_estudiante(request.user):
        raise PermissionDenied(
            "Esta sección es exclusiva para usuarios con rol Estudiante."
        )

    if rol_requerido == ROL_INVESTIGADOR and not es_investigador(request.user):
        raise PermissionDenied(
            "Esta sección es exclusiva para usuarios con rol Investigador."
        )

    return None


def solo_estudiante(vista):
    """Exige sesión iniciada y perfil de Estudiante."""

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        respuesta = _verificar_acceso(request, ROL_ESTUDIANTE)
        if respuesta is not None:
            return respuesta
        return vista(request, *args, **kwargs)

    return envoltura


def solo_investigador(vista):
    """Exige sesión iniciada y perfil de Investigador."""

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        respuesta = _verificar_acceso(request, ROL_INVESTIGADOR)
        if respuesta is not None:
            return respuesta
        return vista(request, *args, **kwargs)

    return envoltura


class AccesoPorRolMixin:
    """Mixin base para vistas basadas en clases."""

    rol_requerido = None

    def dispatch(self, request, *args, **kwargs):
        respuesta = _verificar_acceso(request, self.rol_requerido)
        if respuesta is not None:
            return respuesta
        return super().dispatch(request, *args, **kwargs)


class SoloEstudianteMixin(AccesoPorRolMixin):
    """Equivalente en CBV de ``@solo_estudiante``."""

    rol_requerido = ROL_ESTUDIANTE


class SoloInvestigadorMixin(AccesoPorRolMixin):
    """Equivalente en CBV de ``@solo_investigador``."""

    rol_requerido = ROL_INVESTIGADOR
