"""Pruebas unitarias y funcionales para AgileShock (T-05)."""

from django.core import mail
from django.test import Client, TestCase
from django.urls import reverse

from .models import (
    DecisionMitigacion,
    ESTADO_EN_CURSO,
    ESTADO_FINALIZADA,
    EscenarioRiesgo,
    Estudiante,
    Investigador,
    PartidaSimulacion,
    ROL_ESTUDIANTE,
    Usuario,
)
from .services import (
    cargar_configuracion,
    evaluar_severidad_escenario,
    finalizar_partida_simulacion,
    obtener_rutas_sprites,
    registrar_decision_mitigacion,
)


class AgileShockIntegracionTests(TestCase):
    """Valida RF-01 a RF-06, composición 1..* y lectura de config.yaml."""

    def setUp(self):
        self.client = Client()

        self.user_est = Usuario.objects.create_user(
            email="estudiante@unl.edu.ec",
            password="PasswordSeguro123!",
        )
        self.estudiante = Estudiante.objects.create(
            usuario=self.user_est,
            nombre="Ana Estudiante",
            puntajeAcumulado=0.0,
        )

        self.user_inv = Usuario.objects.create_user(
            email="investigador@unl.edu.ec",
            password="PasswordSeguro123!",
        )
        self.investigador = Investigador.objects.create(
            usuario=self.user_inv,
            nombre="Dr. Carlos Investigador",
            grupoExperimental="Grupo-A",
        )

        self.escenario_critico = EscenarioRiesgo.objects.create(
            titulo="Dependencia crítica en cuello de botella del Sprint",
            normaReferencia="ISO/IEC/IEEE 31010 - Matriz de Probabilidad/Impacto",
            probabilidad=4,
            impacto=5,
            investigador=self.investigador,
        )
        self.opcion_optima = DecisionMitigacion.objects.create(
            escenario=self.escenario_critico,
            partida=None,
            descripcionAccion="Aplicar pair programming y redistribuir tareas del backlog",
            reduccionRiesgo=12.0,
            esOptima=True,
        )

        self.escenario_moderado = EscenarioRiesgo.objects.create(
            titulo="Estimación imprecisa de historias secundarias",
            normaReferencia="ISO/IEC/IEEE 31010 - Juicio de Expertos",
            probabilidad=2,
            impacto=3,
            investigador=self.investigador,
        )
        self.opcion_no_optima = DecisionMitigacion.objects.create(
            escenario=self.escenario_moderado,
            partida=None,
            descripcionAccion="Ajustar estimación al cierre del sprint sin refinar",
            reduccionRiesgo=3.0,
            esOptima=False,
        )

    def test_rf01_registro_y_verificacion_correo(self):
        """RF-01: El registro valida correo, crea perfil y envía token de verificación."""
        response = self.client.post(
            reverse("simulacion:registro"),
            {
                "nombre": "Nuevo Estudiante",
                "email": "nuevo@unl.edu.ec",
                "rol": ROL_ESTUDIANTE,
                "password1": "ClaveSegura2026!",
                "password2": "ClaveSegura2026!",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Usuario.objects.filter(email="nuevo@unl.edu.ec").exists())
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Verifica tu cuenta en AgileShock", mail.outbox[0].subject)

    def test_rf02_separacion_roles_estudiante_investigador(self):
        """RF-02: Estudiante no accede a panel investigador y viceversa (403)."""
        self.client.force_login(self.user_est)
        resp_est_a_inv = self.client.get(reverse("simulacion:panel_investigador"))
        self.assertEqual(resp_est_a_inv.status_code, 403)

        self.client.force_login(self.user_inv)
        resp_inv_a_est = self.client.get(reverse("simulacion:panel_estudiante"))
        self.assertEqual(resp_inv_a_est.status_code, 403)

    def test_rf04_calculo_severidad_alerta_critica_y_sprites(self):
        """RF-04 y RF-06: Severidad >= umbral activa alerta crítica y sprite correspondiente."""
        cfg = cargar_configuracion()["simulacion"]
        umbral = float(cfg.get("umbral_riesgo_critico", 15))
        sprites = obtener_rutas_sprites()

        eval_critica = evaluar_severidad_escenario(self.escenario_critico)
        self.assertEqual(eval_critica["severidad"], 20)
        self.assertGreaterEqual(eval_critica["severidad"], umbral)
        self.assertTrue(eval_critica["es_critico"])
        self.assertEqual(eval_critica["sprite"], sprites["alerta"])

        eval_normal = evaluar_severidad_escenario(self.escenario_moderado)
        self.assertEqual(eval_normal["severidad"], 6)
        self.assertFalse(eval_normal["es_critico"])
        self.assertEqual(eval_normal["sprite"], sprites["neutral"])

    def test_rf05_composicion_cascada_y_actualizacion_puntajes(self):
        """RF-05: DecisionMitigacion vive por composición (CASCADE) y actualiza puntajes."""
        partida = PartidaSimulacion.objects.create(
            estudiante=self.estudiante,
            investigador=self.investigador,
            estado=ESTADO_EN_CURSO,
        )
        partida.escenarios.set([self.escenario_critico, self.escenario_moderado])

        registrar_decision_mitigacion(partida, self.opcion_optima)
        registrar_decision_mitigacion(partida, self.opcion_no_optima)

        self.assertEqual(partida.decisiones.count(), 2)
        self.assertGreater(partida.puntajeObtenido, 0.0)

        finalizar_partida_simulacion(partida)
        partida.refresh_from_db()
        self.estudiante.refresh_from_db()

        self.assertEqual(partida.estado, ESTADO_FINALIZADA)
        self.assertEqual(self.estudiante.puntajeAcumulado, partida.puntajeObtenido)

        puntaje_antes = self.estudiante.puntajeAcumulado
        finalizar_partida_simulacion(partida)
        self.estudiante.refresh_from_db()
        self.assertEqual(self.estudiante.puntajeAcumulado, puntaje_antes)

        partida_id = partida.pk
        partida.delete()
        self.assertEqual(
            DecisionMitigacion.objects.filter(partida_id=partida_id).count(),
            0,
        )

    def test_flujo_completo_vista_partida_y_sprites(self):
        """RF-03, RF-04, RF-05, RF-06: Flujo web completo del estudiante."""
        self.client.force_login(self.user_est)

        resp_inicio = self.client.post(reverse("simulacion:iniciar_partida"))
        self.assertEqual(resp_inicio.status_code, 302)
        partida = PartidaSimulacion.objects.get(estudiante=self.estudiante)

        # Escenario 1 (crítico): alerta crítica y sprite de alerta
        resp_esc1 = self.client.get(
            reverse("simulacion:jugar_partida", args=[partida.pk])
        )
        self.assertEqual(resp_esc1.status_code, 200)
        self.assertContains(resp_esc1, "Riesgo Crítico")
        self.assertContains(resp_esc1, "/static/img/simulacion/image_ed94ad.png")

        self.client.post(
            reverse("simulacion:aplicar_decision", args=[partida.pk]),
            {"opcion_id": self.opcion_optima.pk},
        )

        # Escenario 2 (moderado): sin alerta crítica y sprite neutral
        resp_esc2 = self.client.get(
            reverse("simulacion:jugar_partida", args=[partida.pk])
        )
        self.assertEqual(resp_esc2.status_code, 200)
        self.assertNotContains(resp_esc2, "Riesgo Crítico")
        self.assertContains(resp_esc2, "/static/img/simulacion/image_ed94a9.png")

        self.client.post(
            reverse("simulacion:aplicar_decision", args=[partida.pk]),
            {"opcion_id": self.opcion_no_optima.pk},
        )

        # Cierre de partida: muestra resumen final y sprite de decisión/cierre
        resp_fin = self.client.get(
            reverse("simulacion:jugar_partida", args=[partida.pk])
        )
        self.assertEqual(resp_fin.status_code, 200)
        self.assertContains(resp_fin, "Simulación completada")
        self.assertContains(resp_fin, "/static/img/simulacion/image_ed94c6.png")