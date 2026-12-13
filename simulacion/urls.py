from django.urls import path

from . import views

app_name = "simulacion"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("registro/", views.registro, name="registro"),
    path("iniciar-sesion/", views.iniciar_sesion, name="iniciar_sesion"),
    path("cerrar-sesion/", views.cerrar_sesion, name="cerrar_sesion"),
    path("estudiante/", views.panel_estudiante, name="panel_estudiante"),
    path("investigador/", views.panel_investigador, name="panel_investigador"),
]
