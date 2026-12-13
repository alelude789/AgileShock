# Especificación: Evaluación de Escenarios y Mitigación de Riesgos

## Propósito
Permitir que el estudiante evalúe escenarios de riesgo ágil alineados a la norma ISO/IEC/IEEE 31010 durante una partida de simulación, reciba alertas ante riesgos críticos y aplique decisiones de mitigación que actualicen su puntaje de desempeño de forma objetiva.

## Requisitos Funcionales

### [RF-01] Carga de escenarios de riesgo bajo ISO/IEC/IEEE 31010
**Tipo:** Event-driven
**Descripción:** El sistema SHALL cargar los escenarios de riesgo asociados a la partida (`EscenarioRiesgo`) con su título, norma de referencia, probabilidad e impacto cuando el estudiante inicie o avance en una `PartidaSimulacion`.
**Criterios de aceptación:**
- Cada escenario cargado muestra su `titulo`, `normaReferencia` (ISO/IEC/IEEE 31010) y opciones de mitigación disponibles.
- El sistema impide continuar la simulación si no existen escenarios configurados para la partida.

### [RF-02] Cálculo de severidad del escenario de riesgo
**Tipo:** Ubiquitous
**Descripción:** El sistema SHALL calcular la severidad de cada `EscenarioRiesgo` multiplicando su valor de `probabilidad` por su valor de `impacto` mediante el método `calcularSeveridad()`.
**Criterios de aceptación:**
- Para una probabilidad de 4 y un impacto de 4, el cálculo retorna exactamente un valor de severidad de 16.
- El valor calculado se muestra o utiliza de forma consistente antes de presentar la decisión de mitigación.

### [RF-03] Alerta de riesgo crítico
**Tipo:** State-driven
**Descripción:** El sistema SHALL mostrar una alerta visual de riesgo crítico en la interfaz de simulación cuando la severidad calculada del escenario sea mayor o igual al umbral crítico configurado en `config.yaml` (valor por defecto: 15).
**Criterios de aceptación:**
- Si la severidad es $\ge 15$, se despliega una advertencia destacada de "Riesgo Crítico" antes de registrar la decisión.
- Si la severidad es $< 15$, el flujo continúa sin mostrar la alerta de riesgo crítico.

### [RF-04] Registro y aplicación de decisión de mitigación
**Tipo:** Event-driven
**Descripción:** El sistema SHALL registrar una instancia de `DecisionMitigacion` (`descripcionAccion`, `reduccionRiesgo`, `esOptima`) vinculada por composición a la `PartidaSimulacion` activa y ejecutar `aplicarMitigacion()` cuando el estudiante seleccione una estrategia de mitigación.
**Criterios de aceptación:**
- La decisión queda persistida en base de datos asociada exclusivamente a la partida en curso (`on_delete=models.CASCADE`).
- El sistema actualiza el `puntajeObtenido` de la partida sumando los puntos correspondientes según si `esOptima` es verdadero o falso.

### [RF-05] Actualización de puntaje acumulado al finalizar escenarios
**Tipo:** Event-driven
**Descripción:** El sistema SHALL finalizar la `PartidaSimulacion` (`finalizarPartida()`), cambiar su `estado` a "Finalizada" y sumar el `puntajeObtenido` al `puntajeAcumulado` del `Estudiante` cuando no queden más escenarios pendientes en la partida.
**Criterios de aceptación:**
- Al responder el último escenario, el estado de la partida pasa a "Finalizada".
- El `puntajeAcumulado` del estudiante refleja la suma de su puntaje previo más el `puntajeObtenido` en la partida recién concluida.

## Requisitos No Funcionales
- **Rendimiento:** El cálculo de severidad y el registro de cada decisión de mitigación deben procesarse y responder en menos de 1 segundo en entorno local.
- **Usabilidad:** La interfaz web debe distinguir claramente la alerta de riesgo crítico y las opciones de mitigación mediante etiquetas legibles sin requerir capacitación técnica previa.
- **Mantenibilidad:** Los umbrales de severidad crítica y puntajes por decisión deben leerse desde `config.yaml` sin modificar el código fuente.

## Restricciones Técnicas
- Implementado en Python 3.11+ y Django (arquitectura MTV modular) con persistencia en SQLite.
- Prohibido incluir módulos internos de pre-test, post-test o cálculo del factor de Hake dentro de la aplicación.

## Suposiciones
- El investigador ha cargado previamente al menos un `EscenarioRiesgo` válido en la base de datos.
- El estudiante ya cuenta con un registro activo de `Estudiante` antes de iniciar la simulación.