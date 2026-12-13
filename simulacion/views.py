from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.shortcuts import redirect, render

from .decorators import solo_estudiante, solo_investigador
from .forms import InicioSesionForm, RegistroForm
from .models import ROL_INVESTIGADOR, es_estudiante, es_investigador


def registro(request):
    if request.user.is_authenticated:
        return redirect("simulacion:inicio")

    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                usuario = form.save()

            # La cuenta queda activa de inmediato: se inicia sesión y se
            # redirige directamente al panel del rol registrado.
            login(
                request,
                usuario,
                backend="django.contrib.auth.backends.ModelBackend",
            )
            messages.success(
                request,
                "Tu cuenta fue creada correctamente. Ya puedes usar AgileShock.",
            )
            if form.cleaned_data["rol"] == ROL_INVESTIGADOR:
                return redirect("simulacion:panel_investigador")
            return redirect("simulacion:panel_estudiante")
    else:
        form = RegistroForm()

    return render(request, "simulacion/registro.html", {"form": form})


iniciar_sesion = LoginView.as_view(
    template_name="simulacion/iniciar_sesion.html",
    authentication_form=InicioSesionForm,
    redirect_authenticated_user=True,
)


cerrar_sesion = LogoutView.as_view()


@login_required
def inicio(request):
    if es_estudiante(request.user):
        return redirect("simulacion:panel_estudiante")
    if es_investigador(request.user):
        return redirect("simulacion:panel_investigador")
    return render(request, "simulacion/sin_rol.html")


@solo_estudiante
def panel_estudiante(request):
    return render(
        request,
        "simulacion/panel_estudiante.html",
        {"estudiante": request.user.estudiante},
    )


@solo_investigador
def panel_investigador(request):
    return render(
        request,
        "simulacion/panel_investigador.html",
        {"investigador": request.user.investigador},
    )
