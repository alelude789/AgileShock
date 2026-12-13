"""Decoradores de autorización por rol para AgileShock."""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from .models import es_estudiante, es_investigador


def estudiante_requerido(vista_func):
    """Permite el acceso solo a usuarios autenticados con perfil Estudiante."""

    @login_required
    @wraps(vista_func)
    def _envuelta(request, *args, **kwargs):
        if not es_estudiante(request.user):
            raise PermissionDenied("Acceso restringido al rol de Estudiante.")
        return vista_func(request, *args, **kwargs)

    return _envuelta


def investigador_requerido(vista_func):
    """Permite el acceso solo a usuarios autenticados con perfil Investigador."""

    @login_required
    @wraps(vista_func)
    def _envuelta(request, *args, **kwargs):
        if not es_investigador(request.user):
            raise PermissionDenied("Acceso restringido al rol de Investigador.")
        return vista_func(request, *args, **kwargs)

    return _envuelta