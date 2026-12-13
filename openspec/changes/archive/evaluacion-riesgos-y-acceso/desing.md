# Diseño Técnico: Evaluación de Escenarios, Mitigación de Riesgos y Control de Acceso

## 1. Modelo de Dominio y Relaciones UML (PIM -> PSM)
- **Usuario de autenticación (Django `User` o modelo base de acceso):** Gestiona credenciales y correo electrónico único (`email` / `is_active`), dejando la cuenta activa inmediatamente después del registro, y se vincula mediante relación uno a uno (`OneToOneField`) con el perfil correspondiente según el rol.
- **Estudiante:** Atributos `nombre` (String) y `puntajeAcumulado` (Float). Acciones: iniciar partida, consultar puntaje. Relación de asociación (`0..*`) con `PartidaSimulacion`.
- **Investigador:** Atributos `nombre` (String) y `grupoExperimental` (String). Acciones: configurar escenario, revisar resultados de partida. Relaciones de asociación (`0..*`) con `EscenarioRiesgo` y (`0..*`) con `PartidaSimulacion`.
- **EscenarioRiesgo:** Atributos `titulo` (String), `normaReferencia` (String), `probabilidad` (Int) e `impacto` (Int). Método: `calcularSeveridad()` (`probabilidad * impacto`). Relación de asociación (`1..*` desde `PartidaSimulacion`).
- **PartidaSimulacion:** Atributos `fechaEjecucion`, `puntajeObtenido` (Float) y `estado` (String). Método: `finalizarPartida()`. Contiene por **composición** (`1..*`) a `DecisionMitigacion` (`on_delete=models.CASCADE`).
- **DecisionMitigacion:** Atributos `descripcionAccion` (String), `reduccionRiesgo` (Float) y `esOptima` (Boolean). Método: `aplicarMitigacion()`.

## 2. Arquitectura y Componentes (Django MTV Modular)
- **`config.yaml` + `services.py`:** `services.py` carga de forma centralizada desde `config.yaml` el `umbral_riesgo_critico` (por defecto `15`), las puntuaciones por decisión y las rutas de los *sprites* (`neutral`, `alerta`, `decision`). También encapsula `calcularSeveridad()`, la detección de riesgo crítico, `aplicarMitigacion()` y `finalizarPartida()`.
- **Autenticación y Autorización:** Vistas y formularios para registro con validación de correo, activación inmediata de la cuenta, redirección directa al panel del rol, inicio/cierre de sesión y decoradores/mixins de rol (`solo_estudiante`, `solo_investigador`).
- **Vistas y Plantillas (`simulacion/`):** Flujo de simulación para `Estudiante` (iniciar partida, ver escenario, alerta de riesgo crítico si severidad >= umbral, seleccionar decisión, avanzar hasta finalizar y actualizar `puntajeAcumulado`) y panel para `Investigador` (configurar escenarios y revisar partidas).
- **Recursos Visuales Estáticos:** `image_ed94a9.png` (presentación normal), `image_ed94ad.png` (alerta de riesgo crítico) e `image_ed94c6.png` (confirmación de mitigación o cierre de partida).

## 3. Matriz de Cobertura (Requisitos -> Diseño)
| Requisito | Componente de Diseño |
| :--- | :--- |
| **RF-01** (Registro directo y activación inmediata) | Formulario de registro con validación de correo, vinculación a perfil `Estudiante` o `Investigador`, cuenta activa y redirección directa al panel del rol. |
| **RF-02** (Login y separación por rol) | Vistas de autenticación y guardas de rol que separan rutas de `Estudiante` e `Investigador`. |
| **RF-03** (Carga de escenarios ISO/IEC/IEEE 31010) | Consulta de `EscenarioRiesgo` y validación de disponibilidad al iniciar o avanzar en `PartidaSimulacion`. |
| **RF-04** (Severidad y alerta crítica) | `calcularSeveridad()` en `services.py` comparando contra `umbral_riesgo_critico` de `config.yaml` y renderizando alerta en plantilla. |
| **RF-05** (Mitigación por composición y puntajes) | `DecisionMitigacion` con `ForeignKey(..., on_delete=models.CASCADE)`, `aplicarMitigacion()` y `finalizarPartida()` sumando a `puntajeAcumulado`. |
| **RF-06** (Sprites por estado) | Selección de sprite (`neutral`, `alerta`, `decision`) según estado de escena/alerta/cierre usando `{% static %}`. |