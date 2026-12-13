"""Formularios de autenticación, escenarios y mitigación para AgileShock."""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.core.mail import send_mail
from django.db import transaction
from django.urls import reverse

from .models import (
    DecisionMitigacion,
    EscenarioRiesgo,
    Estudiante,
    Investigador,
    ROL_ESTUDIANTE,
    ROL_INVESTIGADOR,
    ROLES,
)
from .services import generar_token_verificacion_correo

Usuario = get_user_model()


class RegistroUsuarioForm(forms.Form):
    """Registro de cuenta con correo válido, rol y perfil asociado."""

    nombre = forms.CharField(label="Nombre completo", max_length=150)
    email = forms.EmailField(label="Correo electrónico")
    rol = forms.ChoiceField(
        label="Rol",
        choices=ROLES,
        initial=ROL_ESTUDIANTE,
        widget=forms.RadioSelect,
    )
    grupo_experimental = forms.CharField(
        label="Grupo experimental (solo Investigador)",
        max_length=150,
        required=False,
    )
    password1 = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput,
        min_length=8,
    )
    password2 = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput,
        min_length=8,
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if Usuario.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Ya existe una cuenta con este correo.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password1")
        p2 = cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "Las contraseñas no coinciden.")

        rol = cleaned.get("rol")
        grupo = (cleaned.get("grupo_experimental") or "").strip()
        if rol == ROL_INVESTIGADOR and not grupo:
            self.add_error(
                "grupo_experimental",
                "Indica el grupo experimental para el perfil de Investigador.",
            )
        return cleaned

    @transaction.atomic
    def guardar_y_enviar_verificacion(self, request):
        """Crea el usuario y su perfil, y envía el enlace de verificación."""
        email = self.cleaned_data["email"]
        nombre = self.cleaned_data["nombre"].strip()
        rol = self.cleaned_data["rol"]
        password = self.cleaned_data["password1"]

        usuario = Usuario.objects.create_user(
            email=email,
            password=password,
            first_name=nombre,
        )

        if rol == ROL_ESTUDIANTE:
            Estudiante.objects.create(usuario=usuario, nombre=nombre)
        else:
            Investigador.objects.create(
                usuario=usuario,
                nombre=nombre,
                grupoExperimental=self.cleaned_data["grupo_experimental"].strip(),
            )

        token = generar_token_verificacion_correo(usuario)
        enlace = request.build_absolute_uri(
            reverse("simulacion:verificar_correo", args=[token])
        )
        send_mail(
            subject="Verifica tu cuenta en AgileShock",
            message=(
                f"Hola {nombre},\n\n"
                f"Confirma tu correo electrónico ingresando al siguiente enlace:\n"
                f"{enlace}\n"
            ),
            from_email=None,
            recipient_list=[email],
            fail_silently=False,
        )
        return usuario


class LoginCorreoForm(AuthenticationForm):
    """Inicio de sesión usando correo electrónico como nombre de usuario."""

    username = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"autofocus": True}),
    )


class EscenarioRiesgoForm(forms.ModelForm):
    """Creación o edición de escenarios ISO/IEC/IEEE 31010."""

    class Meta:
        model = EscenarioRiesgo
        fields = ["titulo", "normaReferencia", "probabilidad", "impacto"]
        widgets = {
            "probabilidad": forms.NumberInput(attrs={"min": 1, "max": 5}),
            "impacto": forms.NumberInput(attrs={"min": 1, "max": 5}),
        }


class OpcionMitigacionForm(forms.ModelForm):
    """Opción de mitigación vinculada a un escenario de catálogo."""

    class Meta:
        model = DecisionMitigacion
        fields = ["descripcionAccion", "reduccionRiesgo", "esOptima"]