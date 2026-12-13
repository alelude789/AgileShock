"""Carga inicial de escenarios de riesgo y sus opciones de mitigación.

Los datos son de prueba y se alinean con ISO/IEC/IEEE 31010 y con riesgos
frecuentes en metodologías ágiles. No se definen aquí umbrales de riesgo ni
puntuaciones: esos parámetros pertenecen a ``config.yaml`` y se leerán en
T-03 mediante ``services.py``.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from simulacion.models import DecisionMitigacion, EscenarioRiesgo

NORMA_REFERENCIA = "ISO/IEC/IEEE 31010"

ESCENARIOS_INICIALES = (
    {
        "titulo": "Criterios de aceptación ambiguos en el backlog",
        "normaReferencia": NORMA_REFERENCIA,
        "probabilidad": 4,
        "impacto": 4,
        "opciones": (
            (
                "Refinar las historias con criterios de aceptación verificables "
                "y una Definition of Done acordada",
                0.75,
                True,
            ),
            (
                "Revisar el backlog con el Product Owner durante la planificación "
                "del sprint",
                0.45,
                False,
            ),
            (
                "Continuar el desarrollo y validar los criterios al final del sprint",
                0.10,
                False,
            ),
        ),
    },
    {
        "titulo": "Bloqueos técnicos no visibles durante el sprint",
        "normaReferencia": NORMA_REFERENCIA,
        "probabilidad": 5,
        "impacto": 4,
        "opciones": (
            (
                "Registrar cada impedimento en la reunión diaria con responsable "
                "y fecha de resolución",
                0.80,
                True,
            ),
            (
                "Escalar los bloqueos al Scrum Master al finalizar la semana",
                0.35,
                False,
            ),
            (
                "Esperar a que cada integrante resuelva sus bloqueos de forma individual",
                0.05,
                False,
            ),
        ),
    },
    {
        "titulo": "Cambios de alcance sin control durante el sprint",
        "normaReferencia": NORMA_REFERENCIA,
        "probabilidad": 4,
        "impacto": 3,
        "opciones": (
            (
                "Aplicar control de cambios y renegociar el alcance con el "
                "Product Owner",
                0.70,
                True,
            ),
            (
                "Aceptar cambios menores y registrarlos en el backlog para el "
                "siguiente sprint",
                0.40,
                False,
            ),
            (
                "Incorporar todos los cambios sin ajustar la planificación",
                0.00,
                False,
            ),
        ),
    },
    {
        "titulo": "Deuda técnica acumulada en entregas incrementales",
        "normaReferencia": NORMA_REFERENCIA,
        "probabilidad": 3,
        "impacto": 4,
        "opciones": (
            (
                "Reservar capacidad del sprint para refactorización y pruebas "
                "automatizadas",
                0.75,
                True,
            ),
            (
                "Documentar la deuda técnica y priorizarla en el siguiente sprint",
                0.45,
                False,
            ),
            (
                "Postergar la deuda técnica hasta el cierre del proyecto",
                0.00,
                False,
            ),
        ),
    },
    {
        "titulo": "Dependencia externa sin plan de contingencia",
        "normaReferencia": NORMA_REFERENCIA,
        "probabilidad": 5,
        "impacto": 5,
        "opciones": (
            (
                "Definir un plan de contingencia con responsable y seguimiento "
                "periódico",
                0.85,
                True,
            ),
            (
                "Monitorear la dependencia en cada reunión de avance del equipo",
                0.50,
                False,
            ),
            (
                "Asumir que la dependencia estará disponible en la fecha "
                "comprometida",
                0.00,
                False,
            ),
        ),
    },
)


class Command(BaseCommand):
    help = (
        "Carga escenarios de riesgo de prueba alineados a ISO/IEC/IEEE 31010 "
        "y sus opciones de mitigación. La operación es idempotente."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        escenarios_creados = 0
        opciones_creadas = 0

        for datos in ESCENARIOS_INICIALES:
            escenario, escenario_creado = EscenarioRiesgo.objects.update_or_create(
                titulo=datos["titulo"],
                defaults={
                    "normaReferencia": datos["normaReferencia"],
                    "probabilidad": datos["probabilidad"],
                    "impacto": datos["impacto"],
                },
            )
            if escenario_creado:
                escenarios_creados += 1

            for descripcion, reduccion, es_optima in datos["opciones"]:
                _, opcion_creada = DecisionMitigacion.objects.update_or_create(
                    escenario=escenario,
                    partida=None,
                    descripcionAccion=descripcion,
                    defaults={
                        "reduccionRiesgo": reduccion,
                        "esOptima": es_optima,
                    },
                )
                if opcion_creada:
                    opciones_creadas += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Carga inicial completada: "
                f"{escenarios_creados} escenarios nuevos, "
                f"{opciones_creadas} opciones nuevas, "
                f"{EscenarioRiesgo.objects.count()} escenarios en total y "
                f"{DecisionMitigacion.objects.filter(partida__isnull=True).count()} "
                "opciones de mitigación en total."
            )
        )
