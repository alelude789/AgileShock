# Constitución del Proyecto: AgileShock

## Contexto General
- **Proyecto:** AgileShock — Juego serio web para la mitigación de riesgos en metodologías ágiles.
- **Dominio:** Ingeniería de Software y Gestión de Riesgos basada en la norma ISO/IEC/IEEE 31010, aplicado a estudiantes de la Carrera de Computación de la UNL.
- **Stack Tecnológico:** Python 3.11+, Django (arquitectura MTV modular), SQLite, HTML/CSS/JS, PyYAML (`config.yaml`), Git/GitHub.

## Principios del Proyecto para la IA y el Desarrollo
1. **Enfoque SDLC iterativo y MDE/SDD:** Avanzar mediante transformaciones coherentes desde requisitos (EARS) y modelo UML hacia el código en Django y su validación, manteniendo sincronía entre especificación e implementación.
2. **Fidelidad al modelo de dominio y calidad UML:** Respetar estrictamente las entidades y atributos del dominio (`Estudiante` con `nombre` y `puntajeAcumulado`; `Investigador` con `nombre` y `grupoExperimental`; `EscenarioRiesgo`; `PartidaSimulacion`; `DecisionMitigacion`), declarando multiplicidades explícitas y priorizando la composición (`1..*` entre `PartidaSimulacion` y `DecisionMitigacion` con `on_delete=models.CASCADE`) sin sobre-ingeniería.
3. **Autenticación, activación inmediata y roles:** Exigir registro con correo electrónico válido, activación inmediata de la cuenta sin verificación por correo y control de acceso por rol (`Estudiante` vs. `Investigador`) en las vistas y flujos del sistema.
4. **Integración visual con sprites del juego:** Emplear las tres imágenes *pixel art* (`image_ed94a9.png`, `image_ed94ad.png`, `image_ed94c6.png`) en la interfaz según el estado de la simulación sin alterar la lógica de negocio.
5. **Alcance externo de la evaluación educativa:** Mantener fuera de la aplicación el pre-test, el post-test y el cálculo de ganancia normalizada (factor de Hake).
