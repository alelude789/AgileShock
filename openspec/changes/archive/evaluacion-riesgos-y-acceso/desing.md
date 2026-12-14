# Diseño Técnico: Configuración de Escenarios de Riesgo y Mitigaciones por el Investigador

## 1. Modelo de Dominio y Relaciones UML (PIM -> PSM)
- **Usuario de autenticación:** Gestiona credenciales y estado activo, vinculándose mediante relación uno a uno (`OneToOneField`) con el perfil correspondiente.
- **Investigador:** Atributos `nombre` (String) y `grupoExperimental` (String). Acciones: acceder al panel de configuración, registrar escenarios y agregar opciones de mitigación. Relación de asociación (`0..*`) con `EscenarioRiesgo`.
- **EscenarioRiesgo:** Atributos `titulo` (String), `normaReferencia` (String), `probabilidad` (Int) e `impacto` (Int). Método: `calcularSeveridad()` (`probabilidad * impacto`). Relación de composición o asociación (`1..*`) con `DecisionMitigacion`.
- **DecisionMitigacion:** Atributos `descripcionAccion` (String), `reduccionRiesgo` (Float) y `esOptima` (Boolean). Asociada a `EscenarioRiesgo`.

## 2. Arquitectura y Componentes (Django MTV Modular)
- **Control de Acceso y Roles:** Decoradores o validaciones en vistas que verifican autenticación e identidad de `Investigador`, devolviendo HTTP `403` ante accesos no autorizados y redirigiendo al login si no hay sesión activa.
- **Modelos y Formularios (`models.py`, `forms.py`):** Definición de `EscenarioRiesgo` y `DecisionMitigacion`, junto con `EscenarioRiesgoForm` y `MitigacionForm` para validar rangos y datos obligatorios.
- **Vistas y Plantillas (`views.py`, `templates/`):** Panel del investigador para listar escenarios configurados, crear nuevos escenarios con cálculo de severidad y registrar sus opciones de mitigación.
- **Carga Inicial (`management/commands/seed_escenarios.py`):** Comando de consola que inserta escenarios críticos y moderados alineados a ISO/IEC/IEEE 31010 con sus mitigaciones de forma idempotente.

## 3. Matriz de Cobertura (Requisitos -> Diseño)
| Requisito | Componente de Diseño |
| :--- | :--- |
| **RF-01** (Control de acceso al panel del investigador) | Validación de sesión y rol `Investigador` en vistas con respuesta HTTP `403` para no autorizados. |
| **RF-02** (Registro de escenarios ISO/IEC/IEEE 31010) | Modelo `EscenarioRiesgo`, `EscenarioRiesgoForm`, método `calcularSeveridad()` y vista de creación. |
| **RF-03** (Registro y asociación de mitigaciones) | Modelo `DecisionMitigacion`, `MitigacionForm` y vinculación con `EscenarioRiesgo`. |
