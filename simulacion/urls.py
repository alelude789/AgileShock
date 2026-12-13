"""Rutas de la aplicación simulacion en AgileShock."""

from django.urls import path

from . import views

app_name = "simulacion"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("registro/", views.registro, name="registro"),
    path("verificar/<str:token>/", views.verificar_correo, name="verificar_correo"),
    path("iniciar-sesion/", views.iniciar_sesion, name="iniciar_sesion"),
    path("cerrar-sesion/", views.cerrar_sesion, name="cerrar_sesion"),
    path("estudiante/", views.panel_estudiante, name="panel_estudiante"),
    path("estudiante/iniciar/", views.iniciar_partida, name="iniciar_partida"),
    path(
        "estudiante/partida/<int:partida_id>/",
        views.jugar_partida,
        name="jugar_partida",
    ),
    path(
        "estudiante/partida/<int:partida_id>/mitigar/",
        views.aplicar_decision_vista,
        name="aplicar_decision",
    ),
    path("investigador/", views.panel_investigador, name="panel_investigador"),
]