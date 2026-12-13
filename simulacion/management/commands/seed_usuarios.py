"""Comando para poblar usuarios preestablecidos (Estudiante e Investigador)."""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from simulacion.models import Estudiante, Investigador

Usuario = get_user_model()

USUARIOS_INICIALES = [
    {
        "email": "estudiante.demo@agileshock.local",
        "password": "Estudiante2026!",
        "nombre": "Estudiante Demo",
        "rol": "estudiante",
        "puntaje_acumulado": 0.0,
    },
    {
        "email": "investigador.demo@agileshock.local",
        "password": "Investigador2026!",
        "nombre": "Investigador Demo",
        "rol": "investigador",
        "grupo_experimental": "Grupo-Control-2026",
    },
]


class Command(BaseCommand):
    """Crea o actualiza los usuarios preestablecidos de prueba y trabajo."""

    help = "Crea usuarios preestablecidos de Estudiante e Investigador en AgileShock."

    @transaction.atomic
    def handle(self, *args, **options):
        for datos in USUARIOS_INICIALES:
            email = datos["email"].strip().lower()
            usuario, creado = Usuario.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": datos["nombre"],
                    "is_active": True,
                },
            )
            if creado or not usuario.has_usable_password():
                usuario.set_password(datos["password"])
                usuario.first_name = datos["nombre"]
                usuario.is_active = True
                usuario.save(update_fields=["password", "first_name", "is_active"])

            if datos["rol"] == "estudiante":
                Estudiante.objects.get_or_create(
                    usuario=usuario,
                    defaults={
                        "nombre": datos["nombre"],
                        "puntajeAcumulado": datos["puntaje_acumulado"],
                    },
                )
            elif datos["rol"] == "investigador":
                Investigador.objects.get_or_create(
                    usuario=usuario,
                    defaults={
                        "nombre": datos["nombre"],
                        "grupoExperimental": datos["grupo_experimental"],
                    },
                )

            estado = "creado" if creado else "verificado"
            self.stdout.write(
                self.style.SUCCESS(f"[{estado}] {email} ({datos['rol']})")
            )