"""Vistas MTV de AgileShock para autenticación, roles y simulación."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.core import signing
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .decorators import estudiante_requerido, investigador_requerido
from .forms import (
    EscenarioRiesgoForm,
    LoginCorreoForm,
    OpcionMitigacionForm,
    RegistroUsuarioForm,
)
from .models import (
    DecisionMitigacion,
    ESTADO_EN_CURSO,
    EscenarioRiesgo,
    PartidaSimulacion,
    Usuario,
    es_estudiante,
    es_investigador,
)
from .services import (
    cargar_configuracion,
    evaluar_severidad_escenario,
    finalizar_partida_simulacion,
    obtener_escenarios_pendientes,
    obtener_rutas_sprites,
    partida_esta_en_curso,
    registrar_decision_mitigacion,
    seleccionar_sprite,
    validar_token_verificacion_correo,
)


def inicio(request):
    """Redirige según el rol autenticado o envía a inicio de sesión."""
    if not request.user.is_authenticated:
        return redirect("simulacion:iniciar_sesion")
    if es_estudiante(request.user):
        return redirect("simulacion:panel_estudiante")
    if es_investigador(request.user):
        return redirect("simulacion:panel_investigador")
    return render(request, "simulacion/sin_rol.html")


def registro(request):
    """Registra un usuario y envía el enlace de verificación al correo."""
    if request.method == "POST":
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            form.guardar_y_enviar_verificacion(request)
            messages.success(
                request,
                "Cuenta registrada. Revisa tu correo (o la consola en desarrollo) "
                "y abre el enlace de verificación antes de iniciar sesión.",
            )
            return redirect("simulacion:iniciar_sesion")
    else:
        form = RegistroUsuarioForm()

    return render(
        request,
        "simulacion/registro.html",
        {"form": form},
    )


def verificar_correo(request, token):
    """Valida el token de verificación enviado por correo."""
    try:
        datos = validar_token_verificacion_correo(token)
        usuario = get_object_or_404(
            Usuario, pk=datos.get("usuario_id"), email__iexact=datos.get("email", "")
        )
    except (signing.BadSignature, signing.SignatureExpired):
        messages.error(
            request,
            "El enlace de verificación no es válido o ha expirado. Regístrate nuevamente.",
        )
        return redirect("simulacion:registro")

    request.session[f"email_verificado_{usuario.pk}"] = True
    messages.success(
        request,
        "Correo verificado correctamente. Ahora puedes iniciar sesión.",
    )
    return redirect("simulacion:iniciar_sesion")


def iniciar_sesion(request):
    """Autentica al usuario y lo dirige a su panel según su rol."""
    if request.user.is_authenticated:
        return redirect("simulacion:inicio")

    if request.method == "POST":
        form = LoginCorreoForm(request, data=request.POST)
        if form.is_valid():
            usuario = form.get_user()
            login(request, usuario)
            messages.success(request, f"Bienvenido/a, {usuario.email}.")
            return redirect("simulacion:inicio")
    else:
        form = LoginCorreoForm(request)

    return render(
        request,
        "simulacion/iniciar_sesion.html",
        {"form": form},
    )


@require_POST
def cerrar_sesion(request):
    """Cierra la sesión activa."""
    logout(request)
    messages.info(request, "Sesión cerrada.")
    return redirect("simulacion:iniciar_sesion")


@estudiante_requerido
def panel_estudiante(request):
    """Muestra puntaje acumulado, partida activa e historial del estudiante."""
    estudiante = request.user.estudiante
    partidas = estudiante.partidas.prefetch_related("escenarios", "decisiones").all()
    partida_activa = partidas.filter(estado=ESTADO_EN_CURSO).first()

    return render(
        request,
        "simulacion/panel_estudiante.html",
        {
            "estudiante": estudiante,
            "partidas": partidas,
            "partida_activa": partida_activa,
            "total_escenarios": EscenarioRiesgo.objects.count(),
            "sprite_actual": seleccionar_sprite("neutral"),
        },
    )


@estudiante_requerido
@require_POST
def iniciar_partida(request):
    """Crea una nueva PartidaSimulacion con escenarios disponibles."""
    estudiante = request.user.estudiante
    cfg = cargar_configuracion()["simulacion"]
    cantidad = int(cfg.get("escenarios_por_partida", 4))

    escenarios = list(EscenarioRiesgo.objects.order_by("id")[:cantidad])
    if not escenarios:
        messages.warning(
            request,
            "No hay escenarios de riesgo disponibles todavía. Solicita al investigador que cargue escenarios.",
        )
        return redirect("simulacion:panel_estudiante")

    partida = PartidaSimulacion.objects.create(
        estudiante=estudiante,
        investigador=escenarios[0].investigador,
        fechaEjecucion=timezone.now(),
        puntajeObtenido=0.0,
        estado=ESTADO_EN_CURSO,
    )
    partida.escenarios.set(escenarios)
    return redirect("simulacion:jugar_partida", partida_id=partida.pk)


@estudiante_requerido
def jugar_partida(request, partida_id):
    """Muestra el escenario activo, severidad, alerta crítica y opciones de mitigación."""
    estudiante = request.user.estudiante
    partida = get_object_or_404(
        PartidaSimulacion.objects.prefetch_related("escenarios", "decisiones"),
        pk=partida_id,
        estudiante=estudiante,
    )

    if not partida_esta_en_curso(partida):
        return render(
            request,
            "simulacion/jugar_partida.html",
            {
                "partida": partida,
                "estudiante": estudiante,
                "escenario_actual": None,
                "evaluacion": None,
                "opciones": [],
                "sprite_actual": seleccionar_sprite("decision"),
            },
        )

    pendientes = obtener_escenarios_pendientes(partida)
    if not pendientes:
        finalizar_partida_simulacion(partida)
        partida.refresh_from_db()
        messages.success(
            request,
            f"¡Partida finalizada! Puntaje obtenido: {partida.puntajeObtenido:.1f}.",
        )
        return render(
            request,
            "simulacion/jugar_partida.html",
            {
                "partida": partida,
                "estudiante": estudiante,
                "escenario_actual": None,
                "evaluacion": None,
                "opciones": [],
                "sprite_actual": seleccionar_sprite("decision"),
            },
        )

    escenario_actual = pendientes[0]
    evaluacion = evaluar_severidad_escenario(escenario_actual)
    opciones = DecisionMitigacion.objects.filter(
        escenario=escenario_actual,
        partida__isnull=True,
    )

    return render(
        request,
        "simulacion/jugar_partida.html",
        {
            "partida": partida,
            "estudiante": estudiante,
            "escenario_actual": escenario_actual,
            "evaluacion": evaluacion,
            "opciones": opciones,
            "sprite_actual": evaluacion["sprite"],
        },
    )


@estudiante_requerido
@require_POST
def aplicar_decision_vista(request, partida_id):
    """Aplica la opción de mitigación elegida y avanza en la partida."""
    estudiante = request.user.estudiante
    partida = get_object_or_404(
        PartidaSimulacion,
        pk=partida_id,
        estudiante=estudiante,
    )
    if not partida_esta_en_curso(partida):
        return redirect("simulacion:jugar_partida", partida_id=partida.pk)

    opcion_id = request.POST.get("opcion_id")
    opcion = get_object_or_404(DecisionMitigacion, pk=opcion_id, partida__isnull=True)

    decision_creada = registrar_decision_mitigacion(partida, opcion)
    messages.info(
        request,
        f"Decisión aplicada: {decision_creada.descripcionAccion} "
        f"(Puntaje acumulado en partida: {partida.puntajeObtenido:.1f}).",
    )

    if not obtener_escenarios_pendientes(partida):
        finalizar_partida_simulacion(partida)
        messages.success(
            request,
            "Completaste todos los escenarios de la partida.",
        )

    return redirect("simulacion:jugar_partida", partida_id=partida.pk)


@investigador_requerido
def panel_investigador(request):
    """Permite crear/editar escenarios ISO/IEC/IEEE 31010, opciones y revisar partidas."""
    investigador = request.user.investigador
    form_escenario = EscenarioRiesgoForm(prefix="esc")
    form_opcion = OpcionMitigacionForm(prefix="opc")

    escenario_editando = None
    opcion_editando = None
    form_escenario_editar = None
    form_opcion_editar = None

    editar_escenario_id = request.GET.get("editar_escenario")
    editar_opcion_id = request.GET.get("editar_opcion")
    if editar_escenario_id:
        escenario_editando = get_object_or_404(EscenarioRiesgo, pk=editar_escenario_id)
        form_escenario_editar = EscenarioRiesgoForm(
            instance=escenario_editando, prefix="esc_edit"
        )
    if editar_opcion_id:
        opcion_editando = get_object_or_404(
            DecisionMitigacion, pk=editar_opcion_id, partida__isnull=True
        )
        form_opcion_editar = OpcionMitigacionForm(
            instance=opcion_editando, prefix="opc_edit"
        )

    if request.method == "POST":
        accion = request.POST.get("accion")
        if accion == "crear_escenario":
            form_escenario = EscenarioRiesgoForm(request.POST, prefix="esc")
            if form_escenario.is_valid():
                escenario = form_escenario.save(commit=False)
                escenario.investigador = investigador
                escenario.save()
                messages.success(request, f"Escenario '{escenario.titulo}' creado.")
                return redirect("simulacion:panel_investigador")
        elif accion == "crear_opcion":
            form_opcion = OpcionMitigacionForm(request.POST, prefix="opc")
            escenario_id = request.POST.get("escenario_id")
            escenario = get_object_or_404(EscenarioRiesgo, pk=escenario_id)
            if form_opcion.is_valid():
                opcion = form_opcion.save(commit=False)
                opcion.escenario = escenario
                opcion.partida = None
                opcion.save()
                messages.success(
                    request,
                    f"Opción de mitigación agregada a '{escenario.titulo}'.",
                )
                return redirect("simulacion:panel_investigador")
        elif accion == "editar_escenario":
            escenario = get_object_or_404(
                EscenarioRiesgo, pk=request.POST.get("escenario_id")
            )
            form_escenario_editar = EscenarioRiesgoForm(
                request.POST, instance=escenario, prefix="esc_edit"
            )
            if form_escenario_editar.is_valid():
                form_escenario_editar.save()
                messages.success(request, f"Escenario '{escenario.titulo}' actualizado.")
                return redirect("simulacion:panel_investigador")
            escenario_editando = escenario
        elif accion == "editar_opcion":
            opcion = get_object_or_404(
                DecisionMitigacion, pk=request.POST.get("opcion_id"), partida__isnull=True
            )
            form_opcion_editar = OpcionMitigacionForm(
                request.POST, instance=opcion, prefix="opc_edit"
            )
            if form_opcion_editar.is_valid():
                form_opcion_editar.save()
                messages.success(request, "Opción de mitigación actualizada.")
                return redirect("simulacion:panel_investigador")
            opcion_editando = opcion

    escenarios = EscenarioRiesgo.objects.prefetch_related("opciones_mitigacion").all()
    partidas = PartidaSimulacion.objects.select_related("estudiante").prefetch_related(
        "decisiones"
    )
    sprites = obtener_rutas_sprites()

    return render(
        request,
        "simulacion/panel_investigador.html",
        {
            "investigador": investigador,
            "form_escenario": form_escenario,
            "form_opcion": form_opcion,
            "form_escenario_editar": form_escenario_editar,
            "form_opcion_editar": form_opcion_editar,
            "escenario_editando": escenario_editando,
            "opcion_editando": opcion_editando,
            "escenarios": escenarios,
            "partidas": partidas,
            "sprites": sprites,
            "sprite_actual": sprites["neutral"],
        },
    )