# Especificación: Evaluación de Escenarios, Mitigación de Riesgos y Control de Acceso

## Propósito
Proveer un flujo seguro y separado por roles para que estudiantes e investigadores accedan a AgileShock mediante registro con correo electrónico válido y activación inmediata de la cuenta, permitiendo que el estudiante evalúe escenarios de riesgo ágil bajo ISO/IEC/IEEE 31010, reciba alertas ante riesgos críticos, aplique decisiones de mitigación con retroalimentación visual y actualice su puntaje.

## Requisitos Funcionales

### [RF-01] Registro directo con correo válido y rol
**Tipo:** Event-driven
**Descripción:** El sistema SHALL registrar la cuenta con su rol (`Estudiante` o `Investigador`) y redirigir directamente al flujo correspondiente sin enviar correos de verificación ni mostrar pantallas intermedias con enlaces de inicio de sesión cuando el usuario envíe un formulario de registro con un correo válido.
**Criterios de aceptación:**
- Rechaza correos con formato inválido o ya registrados mostrando un mensaje claro de validación.
- No envía correos de verificación ni muestra pantallas intermedias con enlaces para iniciar sesión tras registrar la cuenta.
- Habilita directamente el acceso según el rol seleccionado (`Estudiante` o `Investigador`).

### [RF-02] Inicio de sesión y separación de acceso por rol
**Tipo:** State-driven
**Descripción:** El sistema SHALL autenticar al usuario activo y restringir el acceso a las vistas de su rol (`Estudiante` para partidas y puntaje; `Investigador` para escenarios y revisión de partidas) mientras la sesión permanezca activa.
**Criterios de aceptación:**
- Un `Estudiante` no puede acceder a las vistas de configuración del `Investigador`, ni un `Investigador` a jugar como `Estudiante`.
- Usuarios no autenticados son redirigidos al inicio de sesión.

### [RF-03] Carga de escenarios de riesgo bajo ISO/IEC/IEEE 31010
**Tipo:** Event-driven
**Descripción:** El sistema SHALL cargar los escenarios de riesgo (`EscenarioRiesgo`) con título, norma de referencia, probabilidad e impacto cuando el estudiante inicie o avance en una `PartidaSimulacion`.
**Criterios de aceptación:**
- Muestra el escenario activo alineado a ISO/IEC/IEEE 31010 junto con sus opciones de mitigación.
- Si no hay escenarios disponibles, notifica al usuario e impide iniciar o continuar la partida.

### [RF-04] Cálculo de severidad y alerta de riesgo crítico
**Tipo:** State-driven
**Descripción:** El sistema SHALL calcular la severidad del escenario (`probabilidad * impacto`) y mostrar una alerta de riesgo crítico cuando alcance o supere el umbral definido en `config.yaml` (por defecto: 15) durante la evaluación del escenario.
**Criterios de aceptación:**
- Calcula con exactitud el producto de probabilidad por impacto para cada escenario.
- Activa la alerta visual de riesgo crítico cuando la severidad sea mayor o igual al umbral configurado y la omite cuando sea menor.

### [RF-05] Aplicación de decisión de mitigación y actualización de puntaje
**Tipo:** Event-driven
**Descripción:** El sistema SHALL registrar una `DecisionMitigacion` vinculada por composición (`1..*`) a la `PartidaSimulacion` y actualizar el `puntajeObtenido` de la partida —y el `puntajeAcumulado` del `Estudiante` al finalizar— cuando el estudiante elija una opción de mitigación.
**Criterios de aceptación:**
- Cada `DecisionMitigacion` queda asociada a su `PartidaSimulacion` con eliminación en cascada (`on_delete=models.CASCADE`).
- Al concluir todos los escenarios de la partida, el estado pasa a "Finalizada" y se suma el puntaje obtenido al `puntajeAcumulado` del estudiante.

### [RF-06] Cambio visual del personaje según estado de simulación
**Tipo:** State-driven
**Descripción:** El sistema SHALL mostrar el sprite correspondiente (`image_ed94a9.png` en presentación neutra, `image_ed94ad.png` en alerta de riesgo crítico e `image_ed94c6.png` al confirmar mitigación o cierre) cuando el estudiante se encuentre en dichos estados de la partida.
**Criterios de aceptación:**
- Carga correctamente las tres imágenes estáticas sin errores `404`.
- El cambio de imagen refleja el estado actual del escenario sin alterar severidad ni puntajes.

## Requisitos No Funcionales
- **Seguridad:** Contraseñas cifradas mediante el sistema de autenticación de Django y validación de rol en cada vista protegida.
- **Rendimiento:** Las operaciones de autenticación, cálculo de severidad y registro de mitigación deben responder en menos de 1 segundo en entorno local.
- **Mantenibilidad:** Los umbrales de riesgo crítico y parámetros de puntuación se leen desde `config.yaml`, y el modelo de clases UML guarda correspondencia directa con las entidades y relaciones en código.

## Restricciones Técnicas
- Desarrollado en Python 3.11+, Django (MTV modular) y SQLite.
- Prohibido incluir módulos internos de pre-test, post-test o cálculo del factor de Hake.

## Suposiciones
- Existe al menos un `EscenarioRiesgo` configurado antes de iniciar una simulación.
- Los archivos `image_ed94a9.png`, `image_ed94ad.png` y `image_ed94c6.png` se ubican en la carpeta de archivos estáticos de la aplicación.