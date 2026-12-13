# Constitución / Contexto del Proyecto: AgileShock

## Información General
- **Proyecto:** AgileShock — Juego serio web para la mitigación de riesgos ágiles.
- **Dominio:** Educación en Ingeniería de Software y Gestión de Riesgos (alineado a la norma ISO/IEC/IEEE 31010).
- **Stack Tecnológico:** Python 3.11+, Django (arquitectura MTV modular), SQLite, HTML/CSS/JS, PyYAML (`config.yaml`).

## Principios y Restricciones Obligatorias para la IA
1. **Fidelidad al modelo de dominio:** Respetar estrictamente las entidades y atributos definidos (`Estudiante` con `nombre` y `puntajeAcumulado`; `Investigador` con `nombre` y `grupoExperimental`; `EscenarioRiesgo`; `PartidaSimulacion`; `DecisionMitigacion`). No agregar campos no solicitados.
2. **Alcance externo de la evaluación pedagógica:** La aplicación del pre-test, post-test y el cálculo de la ganancia de aprendizaje normalizada (factor de Hake) se realizan fuera del sistema. Nunca implementar módulos internos de exámenes o cálculo estadístico de aprendizaje.
3. **Integridad por composición:** `DecisionMitigacion` depende por composición (`1..*`) de `PartidaSimulacion` (`on_delete=models.CASCADE`). Al eliminar una partida, deben eliminarse sus decisiones asociadas.
4. **Separación de lógica y configuración:** Toda la lógica de negocio (cálculo de severidad, detección de riesgo crítico, evaluación de decisiones y actualización de puntajes) debe residir en `services.py` leyendo umbrales desde `config.yaml`, manteniendo las vistas (`views.py`) ligeras.
5. **Trazabilidad SDD:** Cada cambio implementado debe corresponder explícitamente a un requisito funcional EARS y a una tarea verificable.
