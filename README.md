# AgileShock — Configuración de Escenarios de Riesgo y Mitigaciones (ISO/IEC/IEEE 31010)

AgileShock es una aplicación web educativa de tipo juego serio enfocada en el aprendizaje práctico de la gestión de riesgos en metodologías ágiles (Scrum y Kanban) bajo el marco de referencia de la norma internacional **ISO/IEC/IEEE 31010**.

Esta entrega centra su alcance en la funcionalidad de **configuración y administración de escenarios de riesgo y sus opciones de mitigación por parte del investigador**, permitiendo parametrizar escenarios, calcular su severidad y definir alternativas de mitigación bajo un flujo controlado por rol.

El proyecto se desarrolla bajo el enfoque de **Desarrollo Dirigido por Especificaciones (Spec-Driven Development - SDD)** utilizando **OpenSpec**, manteniendo trazabilidad entre los principios del proyecto, los requisitos funcionales, el diseño técnico, la lista de tareas y el código fuente.

## Arquitectura y Stack Tecnológico

La aplicación sigue el patrón arquitectónico **Modelo-Template-Vista (MTV)** sobre una estructura monolítica modular en Django, orientada a entornos locales de desarrollo, pruebas y validación académica.

* **Lenguaje y Framework Backend:** Python 3, Django.
* **Base de Datos:** SQLite (desarrollo y pruebas locales).
* **Interfaz y Presentación:** HTML5, CSS3, plantillas de Django.
* **Metodología y Especificaciones:** Spec-Driven Development (SDD) con artefactos OpenSpec (`constitution.md`, `spec.md`, `plan.md` / `design.md`, `tasks.md`).
* **Marco Normativo del Dominio:** Estándar ISO/IEC/IEEE 31010 para evaluación de probabilidad, impacto y severidad del riesgo.

## Estructura del Repositorio

```text
agileshock/
├── openspec/                        # Artefactos de especificación y diseño SDD
│   ├── constitution.md              # Principios y reglas base del proyecto
│   ├── spec.md                      # Especificación de requisitos funcionales y no funcionales
│   ├── plan.md                      # Plan de diseño técnico y estrategia de validación
│   └── tasks.md                     # Lista de tareas trazables por requisito
├── simulacion/                      # Aplicación principal en Django (MTV)
│   ├── management/
│   │   └── commands/                # Comandos de gestión en consola (si aplica)
│   ├── migrations/                  # Migraciones de base de datos
│   ├── templates/                   # Plantillas HTML del panel del investigador
│   ├── forms.py                     # Validación de formularios de escenarios y mitigaciones
│   ├── models.py                    # Modelos del dominio y cálculo de severidad
│   ├── tests.py                     # Pruebas unitarias y de integración
│   └── views.py                     # Controladores y control de acceso por rol
├── static/                          # Recursos estáticos (hojas de estilo e imágenes)
├── manage.py                        # Utilidad de administración de Django
├── requirements.txt                 # Dependencias de Python
└── README.md                        # Documentación general del repositorio
```

## Modelo de Dominio

La funcionalidad se apoya en las siguientes entidades dentro de la aplicación `simulacion`:

1. **Usuario:** Gestiona las credenciales de autenticación y el estado de cuenta, vinculándose mediante relación uno a uno (`OneToOneField`) con el perfil correspondiente.
2. **Investigador:** Perfil con atributos `nombre` y `grupoExperimental`, encargado de acceder al panel de configuración, registrar escenarios y asociar opciones de mitigación.
3. **EscenarioRiesgo:** Representa cada caso de riesgo bajo ISO/IEC/IEEE 31010 mediante `titulo`, `normaReferencia`, `probabilidad`, `impacto` y el cálculo de severidad (`probabilidad * impacto`).
4. **DecisionMitigacion:** Define las opciones de mitigación asociadas a un `EscenarioRiesgo`, incluyendo `descripcionAccion`, `reduccionRiesgo` y `esOptima`.

## Funcionalidades Principales

### 1. Control de Acceso al Panel del Investigador
* Restringe el acceso a las vistas de configuración de escenarios únicamente a usuarios autenticados con perfil de `Investigador`.
* Devuelve respuesta **HTTP 403** ante intentos de acceso por usuarios sin el rol autorizado y redirige al inicio de sesión cuando no hay sesión activa.

### 2. Registro de Escenarios de Riesgo (ISO/IEC/IEEE 31010)
* Permite crear y administrar escenarios de riesgo especificando título, norma de referencia, probabilidad e impacto.
* Valida los datos ingresados mediante formularios de Django y calcula la severidad a partir de probabilidad e impacto.

### 3. Registro y Asociación de Mitigaciones
* Permite asociar opciones de mitigación a cada escenario configurado, registrando la acción propuesta, la reducción de riesgo y si corresponde a una decisión óptima.
* Aplica validaciones de campos obligatorios y rangos para mantener la integridad de los registros.

## Trazabilidad de Requisitos (SDD)

El alcance especificado se organiza en los siguientes requisitos funcionales y su cobertura técnica:

| Código | Requisito Funcional | Cobertura Técnica |
| :--- | :--- | :--- |
| **RF-01** | Control de acceso al panel del investigador | Verificación de autenticación y rol `Investigador` con respuesta HTTP `403` a no autorizados |
| **RF-02** | Registro de escenarios ISO/IEC/IEEE 31010 | Modelo `EscenarioRiesgo`, `EscenarioRiesgoForm`, cálculo de severidad y vista de registro |
| **RF-03** | Registro y asociación de mitigaciones | Modelo `DecisionMitigacion`, `MitigacionForm` y vinculación con `EscenarioRiesgo` |

## Instalación y Ejecución Local

Siga estos pasos para ejecutar el proyecto en un entorno local (Linux):

1. **Clonar el repositorio e ingresar al directorio:**
   ```bash
   git clone <url-del-repositorio>
   cd agileshock
   ```

2. **Crear y activar el entorno virtual:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Aplicar migraciones de base de datos:**
   ```bash
   python3 manage.py migrate
   ```

5. **Iniciar el servidor de desarrollo:**
   ```bash
   python3 manage.py runserver
   ```
   Acceda desde el navegador a `http://127.0.0.1:8000/`.

## Ejecución de Pruebas Automatizadas

Para comprobar el control de acceso por rol, la validación de formularios y el registro de escenarios y mitigaciones, ejecute:

```bash
python3 manage.py test simulacion -v 2
```

## Contexto Académico

Proyecto desarrollado en la **Carrera de Computación** de la **Universidad Nacional de Loja**, dentro de la asignatura de **Gestión de Ingeniería de Software**, aplicando el enfoque de Spec-Driven Development (SDD).