from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import BaseUserCreationForm

from .models import Estudiante, Investigador, Usuario


class UsuarioCreacionAdminForm(BaseUserCreationForm):
    """Formulario de alta en el admin con correo como identificador."""

    class Meta(BaseUserCreationForm.Meta):
        model = Usuario
        fields = ("email",)
        field_classes = {}


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    model = Usuario
    add_form = UsuarioCreacionAdminForm
    ordering = ("email",)
    list_display = ("email", "is_staff", "is_active")
    list_filter = ("is_staff", "is_superuser", "is_active")
    search_fields = ("email", "first_name", "last_name")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Información personal", {"fields": ("first_name", "last_name")}),
        (
            "Permisos",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Fechas", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                ),
            },
        ),
    )


@admin.register(Estudiante)
class EstudianteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "usuario", "puntajeAcumulado")
    search_fields = ("nombre", "usuario__email")


@admin.register(Investigador)
class InvestigadorAdmin(admin.ModelAdmin):
    list_display = ("nombre", "usuario", "grupoExperimental")
    search_fields = ("nombre", "usuario__email", "grupoExperimental")
