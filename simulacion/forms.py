from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    BaseUserCreationForm,
    UsernameField,
)
from django.core.exceptions import ValidationError

from .models import (
    ROL_INVESTIGADOR,
    ROLES,
    Estudiante,
    Investigador,
    Usuario,
)


class RegistroForm(BaseUserCreationForm):
    """Registro de una cuenta con correo válido y rol explícito."""

    nombre = forms.CharField(
        label="Nombre completo",
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "name"}),
    )
    rol = forms.ChoiceField(
        label="Rol",
        choices=ROLES,
        widget=forms.RadioSelect,
    )
    grupo_experimental = forms.CharField(
        label="Grupo experimental",
        max_length=150,
        required=False,
        help_text="Obligatorio únicamente para el rol Investigador.",
    )

    class Meta(BaseUserCreationForm.Meta):
        model = Usuario
        fields = ("email",)
        field_classes = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].label = "Correo electrónico"
        self.fields["email"].widget.attrs.update(
            {"autocomplete": "email", "autofocus": True}
        )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                "Ya existe una cuenta registrada con este correo electrónico."
            )
        return email

    def clean(self):
        cleaned_data = super().clean()
        if (
            cleaned_data.get("rol") == ROL_INVESTIGADOR
            and not cleaned_data.get("grupo_experimental", "").strip()
        ):
            self.add_error(
                "grupo_experimental",
                "El grupo experimental es obligatorio para investigadores.",
            )
        return cleaned_data

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.is_active = True
        if commit:
            usuario.save()
            self._crear_perfil(usuario)
        return usuario

    def _crear_perfil(self, usuario):
        nombre = self.cleaned_data["nombre"].strip()
        if self.cleaned_data["rol"] == ROL_INVESTIGADOR:
            Investigador.objects.create(
                usuario=usuario,
                nombre=nombre,
                grupoExperimental=self.cleaned_data["grupo_experimental"].strip(),
            )
        else:
            Estudiante.objects.create(usuario=usuario, nombre=nombre)


class InicioSesionForm(AuthenticationForm):
    """Login por correo electrónico para cuentas activas."""

    username = UsernameField(
        label="Correo electrónico",
        widget=forms.EmailInput(
            attrs={"autofocus": True, "autocomplete": "email"}
        ),
    )

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Correo electrónico o contraseña incorrectos.",
    }


__all__ = ["RegistroForm", "InicioSesionForm"]
