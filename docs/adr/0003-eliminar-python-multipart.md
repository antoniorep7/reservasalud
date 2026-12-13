# ADR-0003: Eliminar python-multipart en lugar de actualizarla

- **Estado:** aceptada
- **Fecha:** 2026-12-13
- **Decisores:** responsable de calidad de citas-api y equipo de desarrollo

## Contexto
Al activar G1, Trivy bloqueó el PR #16 por `python-multipart` 0.0.17 (E13a). Encontró 4 vulnerabilidades altas:

| CVE | Corregida en |
|---|---|
| CVE-2024-53981 | 0.0.18 |
| CVE-2026-24486 | 0.0.22 |
| CVE-2026-42561 | 0.0.27 |
| CVE-2026-53539 | 0.0.30 |

Según el §8 del plan de ACS, una vulnerabilidad alta hay que corregirla en 7 días.

Antes de actualizar, miramos si la usábamos:
- `grep -rn "multipart\|Form(\|UploadFile" src/` no encuentra nada.
- `pip show python-multipart` sale con `Required-by:` vacío: ninguna otra dependencia la necesita.
- El comentario de `requirements.in` explica el origen: «se añadió para subir justificantes médicos (funcionalidad aplazada)». Esa funcionalidad nunca llegó a terminarse.

Era código muerto en la lista de dependencias, pero con 4 CVE reales: la imagen la instala igual aunque nadie la llame.

## Opciones consideradas
1. **Eliminarla** de `requirements.in` y regenerar `requirements.txt` con `pip-compile`.
2. **Actualizarla** a 0.0.30 o posterior, que corrige las cuatro CVE. Es lo que propondría Dependabot.
3. **Aceptar el riesgo**: añadir las CVE a `.trivyignore` con una justificación, ya que el código no la usa.

## Decisión
Elegimos la opción 1. Actualizar habría arreglado el problema de hoy, pero nos dejaría vigilando y parcheando una librería que no aporta nada, y la próxima CVE volvería a bloquear G1. Ignorar las CVE es peor: abre un hueco en el gate y crea la costumbre de silenciarlo. Una dependencia que no se usa es superficie de ataque gratis, y la forma más barata de proteger ese código es no tenerlo.

Dependabot y nosotros llegamos a soluciones distintas porque él solo ve la versión, no si el paquete se usa. Si vuelve a proponer una actualización de `python-multipart`, se cierra sin fusionar y con un enlace a esta ADR.

Tras quitarla, los 44 tests (caracterización y unitarios) siguieron en verde y G1 pasó con los cuatro checks (E13b). Fusionado en el PR #16.

## Consecuencias
- **Positivas:**
  - Cuatro CVE altas menos, cerradas el mismo día en que se detectaron.
  - Una dependencia menos que vigilar en Dependabot y en el SBOM del Lab 4.
- **Negativas (lo que aceptamos pagar):**
  - Si se retoma lo de los justificantes, habrá que volver a añadirla, ya en una versión sin CVE conocidas y pasando por Trivy.
  - Cualquier endpoint con `Form()` o `UploadFile` fallará al arrancar hasta que se reinstale. Lo vemos más como aviso útil que como problema, pero a quien no lo sepa le pillará por sorpresa.
- **Cómo sabremos si nos equivocamos (indicador y umbral):**
  - **Indicador:** vulnerabilidades altas y críticas en el informe de Trivy de `main`, y presencia de `python-multipart` en `requirements.txt` sin una ADR que lo justifique.
  - **Umbral de fallo:** que alguien necesite subir ficheros y no pueda hacerlo sin reintroducirla. En ese caso esta ADR pasa a «sustituida» por la que documente esa funcionalidad.
