# Especificación: Configuración de Escenarios de Riesgo y Mitigaciones por el Investigador

## Propósito
Proveer un flujo seguro y restringido por rol para que el `Investigador` configure, administre y cargue escenarios de riesgo ágil alineados a **ISO/IEC/IEEE 31010**, junto con sus respectivas opciones de mitigación, manteniendo coherencia entre especificación, diseño y código en **AgileShock**.

## Requisitos Funcionales

### [RF-01] Control de acceso al panel del investigador
**Tipo:** State-driven
**Descripción:** El sistema SHALL permitir el acceso al panel de configuración de escenarios únicamente a usuarios autenticados con perfil de `Investigador`, devolviendo respuesta HTTP `403` (Forbidden) a usuarios sin ese rol y redirigiendo al inicio de sesión a usuarios no autenticados.
**Criterios de aceptación:**
- Un usuario autenticado sin rol `Investigador` recibe respuesta HTTP `403` al solicitar las vistas de configuración.
- Un usuario no autenticado es redirigido a la vista de inicio de sesión.
- Un usuario autenticado con rol `Investigador` accede al panel de gestión de escenarios.

### [RF-02] Registro de escenarios de riesgo bajo ISO/IEC/IEEE 31010
**Tipo:** Event-driven
**Descripción:** El sistema SHALL validar y registrar un `EscenarioRiesgo` con título, norma de referencia, probabilidad e impacto, calculando su severidad (`probabilidad * impacto`) cuando el `Investigador` envíe el formulario de configuración.
**Criterios de aceptación:**
- Rechaza entradas fuera de rango o campos obligatorios vacíos mostrando errores de validación en el formulario.
- Calcula la severidad como `probabilidad * impacto` y persiste el escenario vinculado al `Investigador`.

### [RF-03] Registro y asociación de opciones de mitigación
**Tipo:** Event-driven
**Descripción:** El sistema SHALL registrar una o más `DecisionMitigacion` asociadas a un `EscenarioRiesgo` (descripción de acción, valor de reducción de riesgo e indicador de decisión óptima) cuando el `Investigador` agregue opciones de mitigación.
**Criterios de aceptación:**
- Cada `DecisionMitigacion` queda vinculada a su `EscenarioRiesgo` correspondiente.
- Rechaza valores de reducción de riesgo inválidos o descripciones vacías con mensajes claros en el formulario.

### [RF-04] Carga de datos iniciales de escenarios y mitigaciones
**Tipo:** Event-driven
**Descripción:** El sistema SHALL poblar un conjunto base de escenarios de riesgo (críticos y moderados) y sus opciones de mitigación sin generar duplicados al ejecutar el comando de carga inicial.
**Criterios de aceptación:**
- Crea escenarios críticos y moderados alineados a ISO/IEC/IEEE 31010 con sus mitigaciones asociadas.
- Permite reejecutar el comando de forma idempotente sin duplicar registros existentes.

## Requisitos No Funcionales
- **Seguridad:** Validación explícita de rol `Investigador` en cada vista de configuración y protección contra envío no autorizado de formularios (CSRF).
- **Mantenibilidad:** Correspondencia directa entre el modelo de clases UML (`Usuario`, `Investigador`, `EscenarioRiesgo`, `DecisionMitigacion`) y los modelos ORM de Django.
- **Usabilidad:** Formularios con mensajes de error claros y panel legible para revisar escenarios y mitigaciones registrados.

## Restricciones Técnicas
- Python 3.11+, Django (patrón MTV modular) y SQLite en entorno local.
- Alcance acotado a la configuración de escenarios y mitigaciones por el investigador (sin incluir el flujo de partida del estudiante ni cambio de *sprites* de simulación).

## Suposiciones
- Existen cuentas de prueba con rol `Investigador` y al menos un rol no autorizado para verificar el bloqueo `403`.