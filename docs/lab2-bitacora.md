# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

**Qué hice, qué medí, qué me bloqueó y cómo lo resolví:**

Comprobé las versiones del equipo, dejé el repositorio limpio y saqué la línea base del código heredado: SonarQube Cloud (E4), complejidad con Ruff e historial de Git (E5). También levanté la API y probé a mano la inyección SQL del historial.

Lo primero que me frenó fue copiar el zip: la ruta de la guía tenía `TU_USUARIO` y en mi Windows la carpeta es `Rajaa`. Como el repo ya estaba descomprimido de una sesión anterior, le dije que no a sobrescribir los archivos. Después `git status` me mostraba basura de otro intento (`FETCH_HEAD`, `lab2-inicio`, `main`, todos vacíos) y evidencias E4/E5 antiguas. Las moví a `~/lab2-antiguas`, borré los ficheros vacíos y restauré `INDICE.md` hasta tener el árbol limpio.

El otro bloqueo fue que el `curl` a `localhost:8000` no devolvía nada. Mirando `compose.yaml` vi que la API está publicada en el 18000 (y PostgreSQL en el 15432 y Mailpit en el 11025/18025) para no chocar con otros servicios. Con el puerto bueno funcionó la reserva y la inyección devolvió las cinco citas de la base de datos.

### ✎ Paso 0.2 · Versiones del equipo
Salida de `python3 --version`, `docker --version`, `docker compose version`, `make --version | head -1` y `docker ps -a --filter name=oralab-26ai`:

```
Python 3.12.3
Docker Compose version v5.5.1
GNU Make 4.3
CONTAINER ID   IMAGE                                                COMMAND                  CREATED       STATUS                       PORTS                    NAMES
6238ae479081   container-registry.oracle.com/database/free:latest   "/bin/bash -c $SCRIP…"   7 weeks ago   Exited (255) 7 minutes ago   0.0.0.0:1521->1521/tcp   oralab-26ai
```

¿Qué versión de Docker Compose tengo y por qué la guía pide la 2.x o posterior?
Docker version 29.8.0
Tengo la v5.5.1. La guía pide la 2.x o superior porque a partir de ahí Compose es un plugin de Docker que se llama con `docker compose` (sin guion), y la 1.x era un programa aparte en Python que ya no tiene soporte. El Makefile usa cosas que solo existen en las versiones nuevas, como `docker compose up -d --wait`, que espera a que PostgreSQL y Mailpit estén *healthy* antes de seguir. Con la 1.x `make servicios` no funcionaría. El contenedor `oralab-26ai` es de otra asignatura y está parado, así que no ocupa ninguno de los puertos del lab.

### ✎ Paso A.7 · Política de uso de IA
¿Qué diferencia hay, en la nota, entre copiar una función de una IA y declararlo bien, y dejar que un agente haga mis commits? ¿Por qué creo que la política distingue así los dos casos?

Copiar una función de una IA y declararlo en `docs/lab2-ia.md` está permitido: yo leo el código, lo entiendo, lo pruebo y soy yo quien hace el commit, así que respondo de él. Que un agente haga los commits por mí es otra cosa. En ese caso el historial ya no dice quién decidió cada cambio, y nadie ha revisado de verdad lo que entra. Por eso `verificar_lab2.sh` comprueba que no haya archivos de agente ni commits con una IA como coautora.

Creo que la distinción tiene sentido porque en esta asignatura el historial de Git es parte de la evidencia. Un commit es una firma: "esto lo he hecho y lo he revisado yo". Usar la IA como herramienta no rompe eso si se declara. Delegarle la autoría sí, porque entonces el historial deja de demostrar lo que se supone que demuestra.

### ✎ Paso B.3 · Reglas de negocio de `reservar` y `cancelar`
Una por línea, con el código HTTP y el mensaje que devuelve cada una.

| Regla | Código HTTP | Mensaje |
|---|---|---|
| `reservar`: la especialidad tiene que existir (cardiología, dermatología, medicina general) | 422 | Especialidad desconocida |
| `reservar`: paciente y teléfono son obligatorios | 422 | Faltan datos del paciente |
| `reservar`: teléfono solo con dígitos (y `+` delante), mínimo 9 | 422 | Teléfono no válido |
| `reservar`: el inicio tiene que ser una fecha ISO válida | 422 | Fecha no válida |
| `reservar`: no se puede reservar en el pasado | 422 | No se puede reservar en el pasado |
| `reservar`: no se abre sábado ni domingo | 422 | La consulta no abre en fin de semana |
| `reservar`: las citas empiezan en minuto múltiplo de 15 y segundo 0 | 422 | Las citas empiezan cada 15 minutos |
| `reservar`: el inicio va de 08:00 a 19:30, ambos incluidos | 422 | Fuera del horario de consulta |
| `reservar`: tiene que quedar algún profesional de la especialidad sin cita a esa misma hora | 409 | No hay profesionales libres |
| `reservar`: todo correcto, se guarda y se manda el SMS "Cita confirmada" | 201 | (devuelve id, profesional, especialidad, inicio y fin) |
| `cancelar`: la cita tiene que existir | 404 | La cita no existe |
| `cancelar`: la cita tiene que estar activa | 409 | La cita ya estaba cancelada |
| `cancelar`: la cita no puede haber pasado | 409 | La cita ya ha pasado |
| `cancelar`: hay que cancelar con al menos 24 horas de antelación | 409 | Solo se puede cancelar con 24 horas de antelación |
| `cancelar`: todo correcto, pasa a "cancelada" y se manda el SMS "Cita cancelada" | 204 | (sin cuerpo) |

### ✎ Paso B.4 · Mapa de componentes
(Mapa de navegador o curl, `main.py`, `ServicioCitas`, PostgreSQL, SMTP (Mailpit) y reloj del sistema, con las flechas que salen de `ServicioCitas` hacia algo que no es Python puro marcadas en rojo.)

```
navegador / curl
      │  HTTP (puerto 18000)
      ▼
main.py (FastAPI)
      │  llamada Python: servicio.reservar(...), cancelar(...), historial(...)
      ▼
ServicioCitas ──[ROJA]──▶ PostgreSQL        (create_engine, text(...))
      │
      ├─────────[ROJA]──▶ SMTP / Mailpit    (smtplib.SMTP, puerto 11025)
      │
      └─────────[ROJA]──▶ reloj del sistema (datetime.now())
```

¿Cuántas flechas rojas me han salido? ¿Qué significa eso para probar `reservar` sin arrancar Docker?

Me salen tres: PostgreSQL, el SMTP y el reloj. Las tres las crea o las llama `ServicioCitas` por dentro y ninguna se puede cambiar desde fuera. Eso quiere decir que hoy no hay forma de probar `reservar` sin Docker: el constructor ya conecta con la base de datos y crea las tablas, y como `main.py` instancia el servicio al importarse, ni siquiera se puede cargar la app sin PostgreSQL. Encima, aunque tuviera los contenedores, el reloj hace que el resultado cambie según el momento en que lance la prueba.

### ✎ Paso C.1 · Línea base de SonarQube Cloud (E4)

| Medida | Valor | Qué me dice |
|---|---|---|
| Lines of Code | 431 | Es un servicio pequeño. Casi todo está en `servicio_citas.py` |
| Maintainability rating y número de issues | A (1.0). El número de issues no lo saqué en la consulta a la API, lo miré en la pestaña Issues | La nota es la mejor posible, pero ya se ve que no cuadra con lo que pasa con este código |
| Technical Debt | 36 min | Sonar cree que se arregla todo en media hora larga. Solo cuenta reglas que se pueden detectar, no el diseño |
| Technical Debt Ratio | 0,3 % | Muy por debajo del 5 % que separa la A de la B |
| Security issues y Security Hotspots | 7 vulnerabilidades, 0 hotspots | Aquí sí hay algo serio: una inyección SQL en `historial`, dos contraseñas en el código, dos SMTP sin STARTTLS y dos avisos del Dockerfile |
| Duplications | 0,0 % | No hay bloques copiados lo bastante largos para que Sonar los cuente, aunque el envío de SMS está repetido a mano en `reservar` y `cancelar` |
| Maintainability rating y número de issues | A (1.0), con 18 issues de mantenibilidad (code smells) | 18 problemas y aun así sale una A: cada uno es pequeño (36 min en total), así que la nota no refleja lo difícil que es tocar este código |
### ✎ Paso C.2 · Complejidad ciclomática
Mi cálculo de V(G) para `cancelar` (P y V(G) = P + 1), el valor de Ruff para `reservar` y qué umbral de V(G) propondría para el código nuevo (y por qué):

En `cancelar` cuento cuatro decisiones, los cuatro `if`: la cita no existe, no está activa, ya ha pasado y faltan menos de 24 horas. P = 4, así que V(G) = 4 + 1 = 5. Coincide con lo que da Ruff (`cancelar` is too complex (5 > 1)).

Para `reservar` Ruff da 13 (8 validaciones, el `if` de cardiología, el `try/except`, el `for` y los `if` de dentro).

Para el código nuevo propondría un máximo de 10, que es el valor clásico de McCabe y es lo que puse en RC-3 con `max-complexity = 10`. V(G) es el número mínimo de caminos que hay que probar, así que con 13 necesito 13 casos de prueba solo para pasar por cada camino una vez. Con 10 la función todavía cabe en la cabeza y las pruebas siguen siendo manejables. No lo bajaría más porque una función de validación con 7 u 8 reglas sencillas es razonable (de hecho `validar_solicitud` quedó en 8 tras la refactorización).

### ✎ Paso C.3 · Hotspots y bus factor (E5)

| Archivo | Cambios (commits) | Suma de V(G) de sus funciones | Cambios × V(G) |
|---|---|---|---|
| `src/citas_api/servicio_citas.py` | 10 | 1 + 3 + 13 + 5 + 2 = 24 | 240 |
| `src/citas_api/main.py` | 3 | 1 + 1 + 1 + 1 + 1 = 5 | 15 |

¿Qué archivo es el hotspot y por cuánto? ¿Qué porcentaje de sus cambios hizo una sola persona y qué riesgo supone (bus factor)? ¿Cuántos de los 15 mensajes de commit siguen Conventional Commits?

El hotspot es `servicio_citas.py`, con 240 frente a 15: dieciséis veces más que `main.py`. Es el archivo que más se toca y además el más complejo, así que es donde más probable es meter un fallo.

De sus 10 commits, 8 son de Marta Ruiz (80 %) y 2 de Óscar Lema. El bus factor es prácticamente 1: si Marta se va o se pone de baja, casi nadie conoce cómo funciona ese archivo por dentro. Eso explica también lo de "nadie se atreve a tocarlo".

De los 15 mensajes solo 4 siguen Conventional Commits: `chore: punto de partida del Lab 2`, `feat(dominio): módulo agenda...`, `docs: README` y `fix: cardiología dura 45 minutos`. El resto son cosas como `wip justificantes`, `arreglo cancelar: 24h y SMS` o `hotfix horario hasta 19:30`, sin tipo.

### ✎ Paso C.4 · Ratio de deuda técnica
Cálculo completo: Ratio = D / (c × L) = 36 min / (30 min/línea × 431 líneas) = 36 / 12 930 = 0,0028 = 0,28 % (Sonar lo redondea a 0,3 %). Calificación: A (hasta el 5 %).

¿Refleja la calificación el miedo del equipo a tocar este código? (paso 6)

No. La A sale de dividir 36 minutos entre el coste de reescribir 431 líneas, y como el código es pequeño el cociente sale minúsculo. Pero la fórmula solo cuenta los problemas que Sonar sabe detectar regla a regla. No ve que una clase haga cinco cosas, que `reservar` tenga V(G) = 13, que todo dependa de la base de datos y del reloj, que no haya pruebas ni que el 80 % de los cambios sean de una persona. Eso es justo lo que da miedo al tocarlo, y no aparece en la nota. Por eso en la ADR-0001 escribí que el rating A engaña.

### ✎ Paso C.5 · Inyección SQL
¿Qué severidad le he asignado y por qué? Según el plan de ReservaSalud (crítica 48 h · alta 7 días), ¿de cuánto tiempo dispongo para corregirla? ¿La detectó SonarQube en C.1, y cómo la clasificó?

Le asigné severidad alta. Con `x' OR '1'='1` cualquiera sin autenticarse ve las citas de todos los pacientes, con especialidad y fecha, que son datos de salud (categoría especial del RGPD). Lo comprobé: el historial legítimo de `600111333` tenía 2 citas y la inyección devolvió las 5. No la puse como crítica porque solo permite leer (no modificar ni borrar datos ni tomar el servidor) y la consulta no expone nombres de pacientes. Aun así se podría defender que es crítica por el tipo de datos.

Siendo alta, el plan me da 7 días. La corregí el mismo día: prueba en rojo (E7a), consulta parametrizada con `:t` y prueba en verde (E7b), en el PR #12.

SonarQube sí la detectó en C.1. Es una de las 7 vulnerabilidades: regla `pythonsecurity:S3649`, "SQL Injection via HTTP request in ServicioCitas.historial()", en la línea 179. La clasificó como vulnerabilidad (no como hotspot), porque sigue el dato desde la petición HTTP hasta la consulta.

## Sesión 2 (Partes D a F)

**Qué hice, qué medí, qué me bloqueó y cómo lo resolví:**

Escribí la suite de caracterización: 30 pruebas en `test_reservar.py`, `test_horario.py` y `test_cancelar_historial.py`, más la de seguridad, 31 en total (E6). Hice el plan de ACS v0.1 con los RC-n y la ADR-0001 (PR #19), y la revisión estructural de `servicio_citas.py` junto con la auditoría de la revisión hecha con IA (E8, PR #21).

Al caracterizar encontré un defecto real: una cita de cardiología a las 10:00 (45 min) y otra a las 10:15 van a la misma profesional, porque la disponibilidad solo compara la hora de inicio. No lo arreglé: lo dejé fijado en `test_cardiologia_1000_y_1015...` y abrí el Issue #10, porque la caracterización tiene que retratar lo que hace el sistema hoy, no lo que debería hacer.

Varias veces me bloqueé con la terminal. Pegué código Python directamente en bash en vez de en el fichero, y un heredoc se me quedó a medias y dejó un `IndentationError` en la línea 64. Lo arreglé borrando desde esa línea con `sed -i '64,$d'` y volviendo a añadir la prueba bien indentada.

Para auditar la revisión de la IA probé cada comentario contra la API. Confirmé que una fecha con zona horaria da 500 y que un teléfono con `++` se acepta pero luego no aparece en el historial. Por mi cuenta vi que una hora con microsegundos (`10:00:00.500`) también se acepta.

Lo que no pude terminar fue la F.4: `gh repo list antoniorep17` dice que mi compañero no tiene ningún repositorio, así que no tengo dónde dejar los comentarios todavía.

### ✎ Paso E.3 · Partición de equivalencia del horario

| Clase de equivalencia de la hora de inicio | ¿Válida o no válida? | Representante elegido |
|---|---|---|
| Antes de la apertura | No válida (422, Fuera del horario de consulta) | 07:45 |
| Dentro del horario, en múltiplos de 15 minutos | Válida (201) | 12:00 |
| Después del último inicio permitido | No válida (422, Fuera del horario de consulta) | 19:45 |
| Minuto que no es múltiplo de 15 | No válida (422, Las citas empiezan cada 15 minutos) | 10:10 |
| Sábado o domingo | No válida (422, La consulta no abre en fin de semana) | Sábado en hora válida (`test_fin_de_semana_se_rechaza`) |

### ✎ Paso E.3 · Valores límite

| Límite | Valor justo debajo | Valor en el límite | Valor justo encima |
|---|---|---|---|
| Apertura (08:00), con paso de 15 min | 07:45 → 422 | 08:00 → 201 | 08:15 → 201 |
| Último inicio (19:30), con paso de 15 min | 19:15 → 201 | 19:30 → 201 | 19:45 → 422 |

Cita de cardiología a las 19:30: ¿a qué hora termina? ¿La acepta la API?

Termina a las 20:15 y la API la acepta con 201 (`test_cardiologia_a_las_1930_termina_a_las_2015_y_se_acepta`). El código solo valida que el inicio sea como muy tarde a las 19:30, no mira el fin. No sé si es un fallo: el commit `hotfix horario hasta 19:30` hace pensar que 19:30 es la última hora de inicio a propósito. Lo dejo fijado tal cual y es una pregunta para negocio.

### Paso E.4 · La regla de las 24 horas
Por qué no pude escribir una prueba determinista de la regla de las 24 horas en la caracterización:

Porque `cancelar` compara con `datetime.now()` por dentro y desde la prueba no lo puedo controlar. Para probar el límite necesitaría una cita que empiece justo a 23 h 59 min o a 24 h 01 min de "ahora", y eso depende de cuándo se ejecute el test. Además la cita tiene que caer en día laborable, entre 08:00 y 19:30 y en múltiplo de 15 minutos, así que la mayoría de las veces ni siquiera se puede reservar en ese momento exacto. Y por si fuera poco, `cancelar` llama dos veces a `now()`, con lo que las dos comparaciones usan instantes distintos. Lo único estable era probar un caso lejos del límite (cancelar con días de margen). La regla de verdad la probé en la Parte G con un reloj fijo.

### Paso F.4 · Revisión del repositorio de mi compañero
Enlaces a mis comentarios (al menos tres con Conventional Comments y uno `question:`):
Mi compañero es alopez02-star pero como tuvimos severos problemas, usamos nuestra cuenta secundaria cada uno, de ahí que no tenga esta parte.

## Sesión 3 (Partes G y H)

**Qué hice, qué medí, qué me bloqueó y cómo lo resolví:**

Refactoricé `citas-api` a puertos y adaptadores en cinco commits pequeños (dominio, adaptadores, casos de uso, API y retirada de `ServicioCitas`), con la caracterización en verde después de cada paso: 31 pruebas también sin el servicio heredado (E9, PR #13). Después escribí 13 pruebas unitarias con dobles (repositorio en memoria, notificador espía y reloj fijo) y medí las dos suites (E10a). Comprobé que las unitarias pasan con Docker parado (E10b, PR #14). En la Parte H añadí los tres contratos de import-linter y la prueba de fuego (E11a y E11b, PR #15).

El bloqueo de esta sesión fueron otra vez los heredocs largos: uno se cortó a mitad y tuve que cancelarlo con Ctrl+C y repetirlo entero. En la Parte H, import-linter se negaba a evaluar los contratos `forbidden` hasta que añadí `include_external_packages = true`. Sin eso no mete `fastapi` ni `sqlalchemy` en el grafo.

### ✎ Paso G.2 · De flechas rojas a puertos
¿Qué tres «flechas rojas» de mi mapa de la Parte B se han convertido en puertos? ¿Por qué el reloj es un puerto y no una simple llamada a `datetime.now()`?

Las tres flechas rojas son ahora tres puertos de `dominio/puertos.py`. PostgreSQL pasó a `RepositorioCitas` (adaptador `RepositorioCitasSQL`), el SMTP a `Notificador` (adaptador `NotificadorSMTP`) y el reloj a `Reloj` (adaptador `RelojSistema`).

El reloj es un puerto porque la hora actual es una entrada externa igual que la base de datos: cambia cada vez y no la controlo. Si dejo `datetime.now()` dentro del caso de uso, el resultado depende del momento en que se ejecuta y no puedo probar los límites. Como puerto, en producción le paso el reloj del sistema y en las pruebas un `RelojFijo` que devuelve la hora que yo quiero. Así puedo poner la cita a 24 h 01 min, 24 h 00 min y 23 h 59 min exactos. Además el caso de uso lee la hora una sola vez por operación, así que desaparece lo de las dos llamadas a `now()` con instantes distintos.

### ✎ Paso G.8 · Coste de una suite que no es una pirámide (E10a)
Valores medidos: tc = 82,6 ms por prueba de caracterización; tu = 1,4 ms por prueba unitaria.

T_todas = 400 × 82,6 ms = 33 040 ms ≈ 33,0 s
T_pirámide = 0,9 × 400 × 1,4 ms + 0,1 × 400 × 82,6 ms = 504 ms + 3 304 ms = 3 808 ms ≈ 3,8 s
Cociente = 33,04 / 3,81 ≈ 8,7

¿Cumple mi suite unitaria el requisito de capacidad para ser probado del plan? ¿Es determinista ahora la prueba de las 24 horas? (paso 6)

Sí cumple RC-4. En E10b paré los contenedores con `make parar`, `docker ps` no mostraba nada y las 13 unitarias pasaron igual, en 0,35 s. En las cinco ejecuciones de E10a dieron siempre 13 de 13.

La prueba de las 24 horas ahora sí es determinista. `test_regla_de_24_horas_valores_limite` usa `RelojFijo` y prueba los tres valores (24h01 se puede cancelar, 24h00 también, 23h59 no). Da lo mismo el día o la hora a la que lo lance, el resultado es siempre el mismo.

Con 400 pruebas, que todas fueran de caracterización costaría casi 9 veces más. Y 33 segundos por ejecución es lo que hace que la gente deje de pasar los tests antes de cada commit.

### ✎ Paso H.2 · Dependencia transitiva (E11a)
¿Por qué se rompe también el contrato de los casos de uso si no he tocado `aplicacion/`? ¿Qué me dice eso sobre las dependencias transitivas?

Porque `aplicacion/citas.py` importa `dominio.modelos`, y en la prueba de fuego metí `import smtplib` y `from sqlalchemy import text` en ese fichero. Al cargar los casos de uso se cargan también esos dos módulos, así que `aplicacion` acaba dependiendo de `smtplib` y `sqlalchemy` aunque no lo ponga en ninguno de sus `import`. import-linter sigue la cadena completa y lo muestra: `aplicacion.citas -> dominio.modelos (l.5)` y luego `dominio.modelos -> smtplib (l.2)`.

Me dice que las dependencias se heredan hacia arriba: un import malo en la capa más interna contamina todo lo que depende de ella. Por eso el dominio tiene que ser lo más limpio de todo. Y también que este tipo de fallo se escapa fácil en una revisión, porque el diff de `aplicacion/` está vacío y nadie lo miraría.

## Sesión 4 (Partes I y J)

**Qué hice, qué medí, qué me bloqueó y cómo lo resolví:**

Monté los gates: pre-commit con Ruff, Gitleaks e import-linter (G0), el workflow de calidad con pruebas, Semgrep con la regla propia anti-SQL y Trivy (G1), SonarQube Cloud (G2) y CODEOWNERS con el ruleset (G3). Hice las pruebas de fuego de cada uno (E12a, E12b, E13a, E13b, E14a, E14b, E14c), escribí las ADR-0002 y 0003 y cerré con la release v1.0.0 y su paquete de evidencias (E15). El script de verificación terminó en 32 OK y 0 FALTA.

Esta fue la sesión con más bloqueos:
- Gitleaks bloqueó el commit porque tomó `sonar.projectKey` por una clave de API. Es un identificador público, así que lo añadí a `.gitleaksignore` explicando por qué es un falso positivo.
- Primero puse `TU_ORG` como organización de Sonar y el primer `gh secret set SONAR_TOKEN` se quedó vacío. Saqué la organización real con la API de SonarCloud (`antoniorep7`) y volví a guardar el token.
- G2 fallaba con "You are running CI analysis while Automatic Analysis is enabled". Desactivé el análisis automático en SonarCloud y en la siguiente ejecución pasó.
- Trivy bloqueó el PR por 4 CVE altas en `python-multipart` 0.0.17. Comprobé que nadie la usaba (`grep` sin resultados y `Required-by:` vacío) y la eliminé en vez de actualizarla (ADR-0003).
- En la prueba de fuego de import-linter, Ruff borraba el import sin usar antes de que import-linter llegara a verlo. Tuve que añadir `# noqa: F401` para que la prueba demostrara lo que tenía que demostrar.
- `gh pr create --reviewer antoniorep17` fallaba porque mi compañero aún no había aceptado la invitación, y `gh pr close` sin número no sabía qué PR cerrar.

En la Parte J, Sonar seguía marcando 1 vulnerabilidad: la contraseña por defecto de `DATABASE_URL`, que se había venido desde `servicio_citas.py` a `api/app.py` con la refactorización. La quité en el PR #23 (si falta la variable, el servicio no arranca) y el contador bajó a 0. Métricas finales: 385 líneas, 0 min de deuda, 0 vulnerabilidades, complejidad máxima 8, cobertura del 99,3 %, 44 pruebas y 3 contratos cumplidos.

### ✎ Paso I.4 · Trivy frente a Dependabot
¿Qué ventaja tiene Trivy en el pipeline frente a Dependabot, y qué ventaja tiene Dependabot frente a Trivy? ¿Qué pasa si mañana se publica una CVE nueva de una dependencia que hoy está limpia?

Trivy en el pipeline es un gate: si una dependencia tiene una CVE alta o crítica, el check sale en rojo y el PR no se puede fusionar. Es lo que me pasó con `python-multipart` (E13a). Revisa justo lo que va a entrar en `main` y no depende de que alguien lea una alerta.

Dependabot no bloquea nada, pero vigila el repositorio todo el tiempo aunque nadie esté trabajando. Cuando sale una versión nueva o una CVE, avisa y abre él mismo el PR con la actualización. Trivy solo mira cuando se ejecuta el pipeline.

Si mañana sale una CVE de una dependencia que hoy está limpia, Trivy no se entera hasta la siguiente ejecución, es decir, hasta el siguiente push o PR. Y entonces bloquea ese PR aunque no tenga nada que ver con la dependencia, lo que puede pillar a alguien por sorpresa. Dependabot, en cambio, dará la alerta y propondrá el PR de actualización sin esperar a que nadie toque el código. Por eso tiene sentido usar los dos: Dependabot para enterarse pronto y Trivy para asegurarse de que nada vulnerable llega a `main`.
