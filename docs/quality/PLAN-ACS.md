# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-13 | E031 | Primera versión: línea base (Parte C), requisitos RC-n y gates G0-G3 |

## 1. Propósito, alcance y contexto · Lab 2

`citas-api` es el backend de citas de ReservaSalud, una plataforma SaaS para clínicas privadas. Está hecho en Python con FastAPI, guarda los datos en PostgreSQL y manda los avisos por SMTP (en local y en pruebas usamos Mailpit).

Ahora mismo el servicio cubre:
- `/salud` y consulta de especialidades.
- Reserva de citas: asigna profesional y valida horario y reglas de negocio.
- Cancelación de citas.
- Historial de citas de un paciente a partir de su teléfono.

Queda fuera de este plan, por ahora:
- Pagos.
- El portal o la app que consume la API (es otro equipo y otro repositorio).
- La sugerencia de huecos con IA, que llega en el Lab 3.

Lo usan los pacientes de forma indirecta (a través de la app o el portal, y reciben los avisos), las clínicas y su personal, y nosotros como equipo de desarrollo, con el revisor asignado y el responsable de calidad.

### Punto de partida (Parte C, evidencias E4 y E5)

Casi toda la lógica está en `servicio_citas.py`. No había tests propios, y la base de datos, el envío de correo y el reloj estaban acoplados directamente al código.

Según SonarQube Cloud (E4): 431 líneas (`ncloc`), 36 min de deuda (`sqale_index`), ratio de deuda del 0.3% (rating A), 0.0% de duplicación, 0 hotspots y 7 vulnerabilidades. Entre ellas, una inyección SQL en el historial de pacientes.

En el historial de Git (E5), `servicio_citas.py` acumula 10 commits frente a 3 de `main.py`, y 8 de esos 10 son de la misma persona. Con Ruff (`C901`) la complejidad queda así: `reservar` 13, `cancelar` 5, `crear_tablas` 3 e `historial` 2.

### Requisitos de calidad (RC-n, ISO/IEC 25010:2023)

| ID | Característica | Requisito | Cómo lo medimos |
|---|---|---|---|
| RC-1 | Seguridad (confidencialidad, integridad) | Ninguna vulnerabilidad alta o crítica abierta fuera de plazo (§8) y ninguna consulta SQL montada concatenando o formateando la entrada | Semgrep (con regla propia) y Trivy en G1, SonarQube Cloud en G2, test de regresión `test_historial_no_es_vulnerable_a_inyeccion_sql` |
| RC-2 | Mantenibilidad (modularidad) | 0 contratos de arquitectura rotos en `main` (`layers` y `forbidden` entre `api`, `adaptadores`, `aplicacion` y `dominio`) | `lint-imports` en G0 y G1; ver ADR-0001 y ADR-0002 |
| RC-3 | Mantenibilidad (analizabilidad) | Código nuevo con ratio de deuda ≤ 5% (rating A en `Sonar way`) y ninguna función nueva o modificada con V(G) > 10 | Quality gate de SonarQube en G2 y Ruff `C901` con `max-complexity = 10` en G0 y G1 |
| RC-4 | Mantenibilidad (testabilidad) | Los tests unitarios de dominio y casos de uso pasan sin Docker ni servicios externos, y siempre dan el mismo resultado | `pytest -m "not caracterizacion"` con los contenedores parados (E10b) y en CI |
| RC-5 | Fiabilidad y rendimiento (Lab 5) | Reserva de citas (`POST /citas`) con disponibilidad ≥ 99,5% mensual y latencia p95 ≤ 300 ms, con carga y con fallos provocados | Métricas y pruebas de carga y resiliencia del Lab 5 |

## 2. Marco normativo · Lab 2

RGPD: manejamos datos de contacto y datos de salud ligados a citas, que son categoría especial. Por eso:
- No metemos datos reales de pacientes ni de profesionales en código, fixtures, tests, capturas, logs ni prompts.
- Todas las consultas a la base de datos van parametrizadas, para que nadie pueda ver el historial de otro.

NIS2: es la que nos aplica. Nuestros clientes son clínicas privadas, que como prestadores de asistencia sanitaria entran en el anexo I de la directiva. NIS2 les obliga a cuidar la seguridad de su cadena de suministro (art. 21.2.d), y nosotros somos parte de ella, así que nos lo van a exigir por contrato: gestión de vulnerabilidades con plazos, análisis de dependencias, versiones y hashes fijados y trazabilidad de cambios y releases. El CRA, en cambio, regula productos con elementos digitales que se comercializan, y deja fuera el software como servicio salvo que sea el tratamiento remoto de datos de uno de esos productos. `citas-api` no lo es.
Relación con la Práctica 2: [completar].

AI Act: la futura sugerencia de huecos con IA se considera de riesgo mínimo según el plan de referencia. En el Lab 3 revisaremos si el alcance real lo mantiene o si hacen falta más controles.

## 3. Organización y roles · Lab 2

| Actividad | Autor (E031) | Revisor asignado | Profesor |
|---|---|---|---|
| Código, tests, documentación y evidencias | R | I | C |
| Revisión de PRs | C (responde y corrige) | R / A (revisa y aprueba) | I |
| Plan de ACS | R (propone en PR) | C (revisa) | A / C |
| Incidencias de seguridad y releases | R | C | A |

Fusionar en `main` requiere la aprobación de un propietario según `.github/CODEOWNERS` y los rulesets de GitHub. El autor no puede aprobarse a sí mismo.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error) · Lab 5

Pendiente para el Lab 5. Partiremos de los objetivos de RC-5.

## 5. Estándares y Definition of Done · Lab 2

Un PR está terminado cuando:
1. Enlaza su issue (`Closes #N`) y el título y los commits siguen Conventional Commits.
2. Respeta la arquitectura de ADR-0001 y ADR-0002, y no mezcla una refactorización con cambios de comportamiento que nadie ha pedido.
3. Pasan los tests de caracterización y unitarios, `ruff`, `import-linter` y los checks obligatorios de CI. La excepción son las evidencias que tienen que mostrar justo un bloqueo.
4. La plantilla de PR está rellena, los comentarios de revisión resueltos (con Conventional Comments cuando toque) y las evidencias guardadas sin retocar.
5. El uso de IA, si lo hay, está declarado en `docs/lab2-ia.md` según la política de la asignatura: sin datos reales y sin commits hechos por agentes.

## 6. Estrategia de pruebas · Lab 2 y Lab 3

En este lab ponemos la base:
- Tests de caracterización (Parte E): fijan lo que hace hoy el sistema, tanto las respuestas HTTP como los mensajes enviados, antes de tocar nada. Usamos partición de equivalencia y valores límite.
- Tests unitarios con dobles (Parte G): prueban dominio y casos de uso por separado con un repositorio en memoria (fake), un notificador espía (spy) y un reloj fijo (stub). No necesitan Docker ni dependen de la hora real.

En el Lab 3 añadiremos más cobertura, mutation testing, tests de propiedades y contratos, y pruebas E2E.

## 7. Quality Gates · Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

| Gate | Cuándo | Qué se comprueba | Tipo | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| G0 | Pre-commit local | Estilo, formato, secretos y contratos de arquitectura | Bloqueante | Autor (E031) | Hooks de `pre-commit` (Ruff, Gitleaks, `import-linter`), E12a/E12b | Implantado |
| G1 | PR en CI | Build, tests, SAST con regla anti-SQLi y SCA sin CVE altas o críticas pendientes | Bloqueante | CI / Autor | GitHub Actions (`pytest`, `ruff`, `import-linter`, Semgrep, Trivy), E13a/E13b/E14a | Implantado |
| G2 | Código nuevo | Quality gate `Sonar way`: issues, hotspots, cobertura y duplicación | Bloqueante | SonarQube Cloud / Autor | Check de Sonar en el PR, E13b | Implantado |
| G3 | Antes del merge | Una aprobación de CODEOWNERS y todas las conversaciones resueltas | Bloqueante | Revisor | Aprobación, ruleset, E14b/E14c | Implantado |
| G4 | Release | SBOM, firma y procedencia de artefactos | Bloqueante (sin firma no se despliega) | Pipeline | SBOM y firma en la release | Lab 4 |
| G5 | Integración | E2E y DAST en el entorno de pruebas | Bloqueante para E2E; de aviso para DAST al principio | Pipeline / QA | Informes E2E y DAST | Lab 3 |
| G6 | Despliegue | Canary vigilando métricas y SLO | Bloqueante (rollback automático si se incumple el SLO) | Operaciones | Métricas del canary y registro del despliegue | Lab 5 |

## 8. Seguridad y cadena de suministro · Lab 2 y Lab 4

Plazos de corrección, tomados del plan de referencia:
- Crítica: 48 horas.
- Alta: 7 días.
- Media o baja: se mete en el backlog y se prioriza según el riesgo.

Controles:
- SAST: Semgrep con las reglas estándar y una regla propia (`.semgrep/reservasalud.yml`) que detecta SQL montado con cadenas sin parametrizar. Además, SonarQube Cloud.
- Dependencias: Trivy en CI y Dependabot. Fijamos versiones y hashes, y quitamos las dependencias que no se usan y tienen vulnerabilidades.
- Secretos: Gitleaks en el pre-commit. Las credenciales de CI se guardan como secretos de GitHub (`gh secret set`).
- Divulgación: los fallos de seguridad se documentan y se corrigen en un Security Advisory privado antes de hacerlos públicos.

Lo que ya nos ha pasado en este lab:
- Inyección SQL en el historial (alta). SonarQube la marcó (`pythonsecurity:S3649`) y la confirmamos a mano en C.5: con `x' OR '1'='1` como teléfono, la API devolvía las citas de todos los pacientes. El test de regresión salió en rojo (E7a) y, tras parametrizar la consulta, en verde (E7b). Se corrigió en el PR #12 el mismo día, dentro del plazo de 7 días. Para que no vuelva a pasar, la regla propia de Semgrep bloquea el PR si alguien vuelve a montar la consulta con un f-string (E14a, PR #17).
- `python-multipart` 0.0.17 (alta). Trivy bloqueó G1 con 4 CVE altas (CVE-2024-53981, CVE-2026-24486, CVE-2026-42561 y CVE-2026-53539, E13a). Nadie la usaba: se añadió para unos justificantes médicos que se aplazaron. La eliminamos en el PR #16 en vez de actualizarla (ver ADR-0003), y G1 volvió a verde (E13b).
- Falso positivo de Gitleaks. Marcó `sonar.projectKey` en `sonar-project.properties` como `generic-api-key`. Lo revisamos: es un identificador público del proyecto, y el token de verdad está en el secreto `SONAR_TOKEN`. Lo excluimos solo por su fingerprint en `.gitleaksignore`, con un comentario que explica por qué, en vez de desactivar la regla.

- Contraseña de desarrollo como valor por defecto de `DATABASE_URL` en `api/app.py` (Sonar `secrets:S6698`, BLOCKER). Venía del `servicio_citas.py` original y se movió con la refactorización. Quitamos el valor por defecto: si falta la variable, el servicio no arranca. La URL de desarrollo solo está en `compose.yaml` y en `conftest.py`. PR #23.

## 9. Despliegue y gestión de cambios · Lab 4

Pendiente para el Lab 4 (clúster, imágenes firmadas y GitOps).

## 10. Observabilidad e incidentes · Lab 5

Pendiente para el Lab 5 (trazas, métricas, logs estructurados e incidentes).

## 11. Fiabilidad y resiliencia · Lab 5

Pendiente para el Lab 5 (fallos de dependencias, timeouts y caos).

## 12. Métricas e informes · Lab 2 y Lab 5

| Métrica | Fuente | Línea base (Parte C) | v1.0.0 (Parte J) |
|---|---|---|---|
| Líneas de código (`ncloc`) | SonarQube (E4) | 431 | 385 |
| Deuda técnica (`sqale_index`) | SonarQube (E4) | 36 min | 0 min |
| Ratio de deuda (`sqale_debt_ratio`) | SonarQube (E4) | 0.3% (A) | 0.0% (A) |
| Duplicación | SonarQube (E4) | 0.0% | 0.0% |
| Vulnerabilidades / hotspots | SonarQube (E4) | 7 / 0 | 0 / 0 |
| Complejidad máxima | Ruff `C901` (E5) | 13 (`reservar`) | 8 (`validar_solicitud`) |
| Concentración de cambios | `git log` / `shortlog` (E5) | `servicio_citas.py`: 10 commits, 8 de la misma persona | `servicio_citas.py` eliminado; la lógica está repartida en `dominio`, `aplicacion`, `adaptadores` y `api` |
| Contratos de arquitectura | `lint-imports` | 0 (no había ninguno definido) | 3 cumplidos, 0 rotos |
| Tests / cobertura | `pytest` / SonarQube | Solo el test de ejemplo | 44 (31 de caracterización y 13 unitarios) / 99.3% |

## 13. Riesgos · Lab 2

| Riesgo | Prob. | Impacto | Qué hacemos |
|---|---|---|---|
| Todo el conocimiento de `servicio_citas.py` en una persona (8 de 10 commits) y lógica muy acoplada | Alta | Alto | Pasar a puertos y adaptadores poco a poco, dejar las decisiones en ADR y obligar a revisión con CODEOWNERS |
| Inyección SQL que exponga datos de salud | Media | Alto | Consultas con `text(...)` de SQLAlchemy y parámetros con nombre, test de regresión y regla de Semgrep en G1 |
| Dependencias con CVE, incluidas algunas que ni se usan | Media | Alto | Revisar qué se usa de verdad, quitar o actualizar el resto y bloquear CVE altas o críticas con Trivy y Dependabot |
| Romper algo al refactorizar sin tests previos | Alta | Medio | Escribir primero los tests de caracterización (E) y los unitarios (G), y solo después quitar el código antiguo |

## 14. Mejora continua y revisión · Lab 2

Revisamos el plan en cada lab (del 2 al 5) y también cuando hay un incidente de seguridad, un hallazgo importante o cambia el alcance o la normativa. Cualquier cambio entra por PR, con la revisión del compañero y los gates en verde. El plan vive en `docs/quality/PLAN-ACS.md`, así que su historia queda en Git junto con los PRs y las evidencias.
