# Lista de Tareas: Configuración de Escenarios por el Investigador

- [x] **T-01 (RF-01):** Verificar y aplicar la restricción de rol `Investigador` en las vistas de configuración, garantizando redirección a login sin sesión y respuesta HTTP `403` para otros roles.
- [x] **T-02 (RF-02):** Definir y validar el modelo `EscenarioRiesgo` y su formulario (`EscenarioRiesgoForm`), incluyendo el cálculo de severidad (`probabilidad * impacto`).
- [x] **T-03 (RF-03):** Definir y validar el modelo `DecisionMitigacion` y su formulario (`MitigacionForm`) vinculados a `EscenarioRiesgo`.
- [x] **T-04 (RF-02, RF-03):** Implementar las vistas y plantillas HTML del panel del investigador para registrar escenarios y agregar opciones de mitigación.
- [x] **T-05 (RF-04):** Implementar y probar el comando de carga inicial con escenarios críticos y moderados y sus mitigaciones.
- [x] **T-06 (RF-01 a RF-04):** Ejecutar pruebas unitarias/de integración y comprobar coherencia entre `spec.md`, `plan.md`, diagramas y código implementado.