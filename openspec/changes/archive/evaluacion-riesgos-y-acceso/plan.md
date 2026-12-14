# Plan de Diseño Técnico: Configuración de Escenarios por el Investigador

## Enfoque Arquitectónico
La funcionalidad se implementa dentro de la aplicación `simulacion` bajo el patrón **Modelo-Template-Vista (MTV)** de Django sobre una base de datos SQLite:

* **Modelos (`simulacion/models.py`):**
  * `Usuario`: autentica al usuario y expone la verificación de rol de investigador.
  * `Investigador`: perfil vinculado a `Usuario` (`nombre`, `grupoExperimental`) que crea y administra escenarios.
  * `EscenarioRiesgo`: almacena `titulo`, `normaReferencia`, `probabilidad`, `impacto` y el cálculo de severidad (`probabilidad * impacto`).
  * `DecisionMitigacion`: entidad asociada a `EscenarioRiesgo` con `descripcionAccion`, `reduccionRiesgo` y `esOptima`.
* **Vistas y Control de Acceso (`simulacion/views.py`):**
  * Verificación de autenticación y pertenencia al perfil `Investigador`, retornando `HttpResponseForbidden` (`403`) ante accesos no autorizados.
  * Vistas para listar escenarios configurados, crear/editar un `EscenarioRiesgo` y registrar sus `DecisionMitigacion`.
* **Formularios (`simulacion/forms.py`):**
  * `EscenarioRiesgoForm` y `MitigacionForm` con validación de rangos numéricos y campos requeridos.
* **Plantillas (`simulacion/templates/`):**
  * Vista de panel del investigador y formularios HTML para escenarios y mitigaciones.
* **Comando de Carga Inicial (`simulacion/management/commands/seed_escenarios.py`):**
  * Script de consola que inserta escenarios de ejemplo (riesgo crítico y moderado) y sus mitigaciones de forma idempotente.

## Estrategia de Validación
* **Pruebas automatizadas (`simulacion/tests.py`):** cobertura de redirección sin sesión, respuesta `403` para rol no autorizado, acceso y guardado de `EscenarioRiesgo` y `DecisionMitigacion`, cálculo de severidad y ejecución del comando de carga inicial.
* **Verificación manual:** recorrido en navegador del panel del investigador con datos de prueba críticos y moderados.