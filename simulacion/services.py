"""Servicios de dominio y lectura de configuración para AgileShock."""

from pathlib import Path
from typing import Any

from django.conf import settings
from django.core import signing
from django.db import transaction

from .models import (
    DecisionMitigacion,
    ESTADO_EN_CURSO,
    ESTADO_FINALIZADA,
    EscenarioRiesgo,
    Estudiante,
    PartidaSimulacion,
    Usuario,
)

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


DEFAULT_CONFIG: dict[str, Any] = {
    "simulacion": {
        "umbral_riesgo_critico": 15,
        "puntos_decision_optima": 100.0,
        "puntos_decision_no_optima": 35.0,
        "penalizacion_decision_deficiente": -15.0,
        "escenarios_por_partida": 4,
    },
    "visual": {
        "sprites": {
            "neutral": "simulacion/img/image_ed94a9.png",
            "alerta": "simulacion/img/image_ed94ad.png",
            "decision": "simulacion/img/image_ed94c6.png",
        }
    },
}


def _candidatos_config_yaml() -> list[Path]:
    """Devuelve las rutas posibles donde puede ubicarse config.yaml."""
    base_dir = Path(settings.BASE_DIR)
    return [
        base_dir / "openspec" / "config.yaml",
        base_dir / "config.yaml",
    ]


def cargar_configuracion() -> dict[str, Any]:
    """Carga ``config.yaml`` fusionando valores con ``DEFAULT_CONFIG``."""
    config: dict[str, Any] = {
        "simulacion": dict(DEFAULT_CONFIG["simulacion"]),
        "visual": {
            "sprites": dict(DEFAULT_CONFIG["visual"]["sprites"]),
        },
    }

    if yaml is None:
        return config

    for ruta in _candidatos_config_yaml():
        if ruta.exists() and ruta.is_file():
            try:
                with ruta.open("r", encoding="utf-8") as archivo:
                    data = yaml.safe_load(archivo) or {}
            except OSError:
                break

            if isinstance(data, dict):
                sim_data = data.get("simulacion")
                if isinstance(sim_data, dict):
                    for clave, valor in sim_data.items():
                        if valor is not None:
                            config["simulacion"][clave] = valor

                visual_data = data.get("visual")
                if isinstance(visual_data, dict):
                    sprites_data = visual_data.get("sprites")
                    if isinstance(sprites_data, dict):
                        for estado_img, ruta_img in sprites_data.items():
                            if ruta_img:
                                config["visual"]["sprites"][estado_img] = str(
                                    ruta_img
                                ).lstrip("/")
            break

    return config


def obtener_umbral_riesgo_critico() -> float:
    """Devuelve el umbral de severidad crítica configurado."""
    cfg = cargar_configuracion()
    return float(cfg["simulacion"].get("umbral_riesgo_critico", 15))


def obtener_rutas_sprites() -> dict[str, str]:
    """Devuelve las rutas estáticas de los sprites del juego."""
    cfg = cargar_configuracion()
    sprites = cfg["visual"].get("sprites") or {}
    return {
        "neutral": str(
            sprites.get("neutral", DEFAULT_CONFIG["visual"]["sprites"]["neutral"])
        ),
        "alerta": str(
            sprites.get("alerta", DEFAULT_CONFIG["visual"]["sprites"]["alerta"])
        ),
        "decision": str(
            sprites.get("decision", DEFAULT_CONFIG["visual"]["sprites"]["decision"])
        ),
    }


def seleccionar_sprite(estado_visual: str = "neutral") -> str:
    """Selecciona la ruta del sprite según ``neutral``, ``alerta`` o ``decision``."""
    sprites = obtener_rutas_sprites()
    return sprites.get(estado_visual, sprites["neutral"])


def evaluar_severidad_escenario(escenario: EscenarioRiesgo) -> dict[str, Any]:
    """Calcula la severidad del escenario y determina si es riesgo crítico."""
    severidad = escenario.calcularSeveridad()
    umbral = obtener_umbral_riesgo_critico()
    es_critico = severidad >= umbral
    return {
        "severidad": severidad,
        "umbral": umbral,
        "es_critico": es_critico,
        "sprite": seleccionar_sprite("alerta" if es_critico else "neutral"),
    }


def calcular_puntos_decision(decision: DecisionMitigacion) -> float:
    """Calcula los puntos asociados a una opción o decisión de mitigación."""
    cfg = cargar_configuracion()["simulacion"]
    if decision.esOptima:
        return float(cfg.get("puntos_decision_optima", 100.0))
    if float(decision.reduccionRiesgo) > 0:
        return float(cfg.get("puntos_decision_no_optima", 35.0))
    return float(cfg.get("penalizacion_decision_deficiente", -15.0))


@transaction.atomic
def registrar_decision_mitigacion(
    partida: PartidaSimulacion,
    opcion: DecisionMitigacion,
) -> DecisionMitigacion:
    """Registra una decisión de mitigación en composición con ``PartidaSimulacion``.

    Actualiza ``puntajeObtenido`` de la partida y ejecuta ``aplicarMitigacion()``.
    """
    decision_registrada = DecisionMitigacion.objects.create(
        partida=partida,
        escenario=opcion.escenario,
        descripcionAccion=opcion.descripcionAccion,
        reduccionRiesgo=opcion.reduccionRiesgo,
        esOptima=opcion.esOptima,
    )
    decision_registrada.aplicarMitigacion()

    puntos = calcular_puntos_decision(decision_registrada)
    partida.puntajeObtenido = float(partida.puntajeObtenido) + puntos
    partida.save(update_fields=["puntajeObtenido"])
    return decision_registrada


@transaction.atomic
def finalizar_partida_simulacion(partida: PartidaSimulacion) -> PartidaSimulacion:
    """Finaliza la partida y acumula su puntaje en el ``Estudiante`` una sola vez."""
    partida_actual = PartidaSimulacion.objects.select_for_update().get(pk=partida.pk)
    if partida_actual.estado == ESTADO_FINALIZADA:
        return partida_actual

    partida_actual.finalizarPartida()

    estudiante: Estudiante = Estudiante.objects.select_for_update().get(
        pk=partida_actual.estudiante_id
    )
    estudiante.puntajeAcumulado = float(estudiante.puntajeAcumulado) + float(
        partida_actual.puntajeObtenido
    )
    estudiante.save(update_fields=["puntajeAcumulado"])
    return partida_actual


def generar_token_verificacion_correo(usuario: Usuario) -> str:
    """Genera un token firmado para verificar el correo del usuario."""
    return signing.dumps(
        {"usuario_id": usuario.pk, "email": usuario.email},
        salt="agileshock-verificacion-correo",
    )


def validar_token_verificacion_correo(
    token: str,
    max_age: int = 86400,
) -> dict[str, Any]:
    """Valida un token de verificación de correo con expiración en segundos."""
    return signing.loads(
        token,
        salt="agileshock-verificacion-correo",
        max_age=max_age,
    )


def obtener_escenarios_pendientes(partida: PartidaSimulacion) -> list[EscenarioRiesgo]:
    """Devuelve los escenarios de la partida aún no respondidos."""
    respondidos_ids = set(
        partida.decisiones.exclude(escenario__isnull=True).values_list(
            "escenario_id", flat=True
        )
    )
    return [
        escenario
        for escenario in partida.escenarios.order_by("id")
        if escenario.pk not in respondidos_ids
    ]


def partida_esta_en_curso(partida: PartidaSimulacion) -> bool:
    """Indica si la partida sigue activa."""
    return partida.estado == ESTADO_EN_CURSO