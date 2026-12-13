He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E031

## Entrada 1

- **Herramienta:** Claude (Anthropic), en el chat de claude.ai. Uso como tutor: no ejecuta nada en mi equipo ni hace commits.
- **Prompt (literal, copiado tal cual):**
  (Adjuntos: el enunciado CS-T2-03_LAB_Lab2_Diagnostico_Plan_ACS_Arquitectura_ESTUDIANTE_1.pdf y reservasalud-lab2.zip)
  Tengo que hacer el siguiente trabajo, vas a hacerme de guia diciendome lo que debo de ir ejecutando, y yo te iré pegando el resultado de esas acciones y me diras si voy bien o mal. Con respecto a la bitacora de la IA, ve escribiendo tu los prompts o consultas que te hago (rellenando con toda la informacion necesaria que te pide) evita escribir consultas como (como lo hago, pasamelo otra vez, esto no va etc...)
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica (solo me indica qué órdenes de la guía ejecutar y revisa las salidas que le pego)
- **Dónde lo usé (parte, archivo o pregunta):** Todo el Lab 2, Partes 0 a J, como guía del orden de los pasos
- **Propósito (para qué lo necesitaba):** Tener un tutor que me diga qué paso de la guía toca, adapte las órdenes a mi repositorio (por ejemplo, los puertos 18000 y 18025 de compose.yaml) y me diga si la salida que obtengo es la esperada
- **Qué hace (con mis palabras; línea a línea si es corto):** Me dice en qué orden ejecutar las órdenes de la guía y me avisa cuando algo no coincide con mi repositorio (como los puertos). Yo ejecuto cada orden en mi terminal, le pego la salida y me dice si es la esperada o qué tengo que corregir. Los commits, los PR y las evidencias los hago yo.
- **Evidencia de ejecución:** no aplica
git switch main && git pull
git switch -c docs/declaracion-ia
cat >> docs/lab2-ia.md <<'FIN_IA'

## Entrada 2 · Sesión del 13/12/2026 con Claude: tutor del resto del laboratorio (organización y planificación)
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  - Tengo que realizar la siguiente tarea, actuaras como tutor y guia, diciendome lo que debo de hacer y pasandome los comandos que me proporciona la guía. Además, si pide un md sobre el uso de la IA, irás añadiendo automáticamente las consultas que te haga allí. (adjunté la guía del Lab 2 en PDF)
  - Recalcar que todo el tema de preguntas de comprobación, rellenar parte de la bitacora de IA y todo lo que forme parte de documentación lo haré al final de la práctica, recuerdamelo
  - Empecemos
  - Cuanto % de practica llevo hecha
  - Vale, tengo que terminarlo en 1h aprox, vamos a ir rapido
  - Antes de continuar, que % de la practica llevo?
  - Sigamos entonces · continuemos · Vale, continuemos
  - Por ahora lo dejaré, no tengo tiempo, que me queda por hacer
  - Que es lo siguiente que debo hacer
  - vamos a por lab2-ia · Solo me sale (pegué mi docs/lab2-ia.md) · Como hago esto Abre el archivo de la tarjeta y copia todo su texto. · Ya estaría
- **Código recibido:** no aplica (órdenes de la propia guía, en el orden de los pasos)
- **Dónde lo usé:** todo el laboratorio
- **Propósito:** que me orientara en el orden de los pasos y me llevara una lista de lo pendiente
- **Qué hace:** básicamente me hacía de agenda. Yo le preguntaba qué tocaba o cuánto me quedaba, y me contestaba con el siguiente paso de la guía y la lista de lo que faltaba. No escribió código en esta parte; las órdenes eran las de la guía, solo que en orden.
- **Evidencia de ejecución:** no aplica

## Entrada 3 · Parte 0, A y B: comprobar el entorno y el estado del repositorio
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  (pegué las salidas de python3/git/gh/code --version, apt install make, docker run hello-world, docker compose version, ls /mnt/c/Users/, git status, git log, git branch -a, gh pr list y verificar_lab2.sh)
- **Código recibido:** órdenes de limpieza de archivos sueltos:
  ```bash
  mkdir -p ~/lab2-antiguas
  mv docs/evidencias/lab2/E4_20261201T194508Z.txt docs/evidencias/lab2/E5_20261201T194638Z.txt docs/evidencias/lab2/E2b_20261206T142851Z.txt ~/lab2-antiguas/
  git restore docs/evidencias/lab2/INDICE.md
  rm FETCH_HEAD lab2-inicio main docs/ia-y-evidencias
  rm plantillas/dependabot.yml plantillas/pull_request_template.md
  ```
- **Dónde lo usé:** Parte 0 y comprobación del estado del repositorio antes de la Parte C
- **Propósito:** saber qué partes tenía hechas y dejar el repositorio limpio
- **Qué hace:** el `mkdir` y el `mv` sacan del repo las evidencias viejas (las del 1 y el 6 de diciembre) a una carpeta aparte, para no perderlas pero que no se mezclen con las que iba a generar ahora. El `git restore` deshace el cambio a medias que tenía en `INDICE.md`. El primer `rm` borra cuatro ficheros vacíos que se me crearon al pegar mal unas órdenes (`FETCH_HEAD`, `lab2-inicio`, `main` y `docs/ia-y-evidencias`). El segundo quita dos copias de `plantillas/` que ya estaban en `.github/` y eran idénticas (lo comprobé antes con `diff`).
- **Evidencia de ejecución:** `git status` → working tree clean; verificar_lab2.sh con 12 OK

## Entrada 4 · Parte C: diagnóstico
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  (pegué las salidas del curl a la API de SonarQube Cloud, de ruff C901, de git log/shortlog, de make arrancar y de los curl de la inyección SQL)
- **Código recibido:**
  ```bash
  curl -s "https://sonarcloud.io/api/issues/search?componentKeys=antoniorep7_reservasalud&types=VULNERABILITY&ps=20" | python3 -c "import sys,json; [print(i['line'] if 'line' in i else '-', i['rule'], '·', i['message']) for i in json.load(sys.stdin)['issues']]"
  ```
- **Dónde lo usé:** Parte C (C.1 a C.5)
- **Propósito:** interpretar las métricas, descubrir que la API usa el puerto 18000 y comprobar si SonarQube detectó la inyección
- **Qué hace:** le pide a SonarCloud la lista de vulnerabilidades del proyecto, que viene en JSON, y el trozo de Python la resume en una línea por vulnerabilidad: número de línea, regla y mensaje. Así vi que la inyección del historial salía como `pythonsecurity:S3649` en la línea 179, y que el resto eran las contraseñas escritas en el código y el SMTP sin STARTTLS.
- **Evidencia de ejecución:** E4_20261213T155414Z.txt, E5_20261213T155601Z.txt (PR #9)

## Entrada 5 · Parte E.2: pruebas de caracterización de la reserva
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  - el python deberia de ser asi? def test_hora_ocupada_asigna_el_siguiente_profesional(cliente): (…mi versión de la prueba…)
  - Se ha caido mi terminal ubuntu
  - Es necesario cambiarlo si me sale asi? (…grep del comentario del Issue…)
  - esta sirve? sed -i '70s|#.*|# Comportamiento actual (…)|' tests/caracterizacion/test_reservar.py
  - intente cambiarlo pero me da error (captura del aviso de VS Code)
  - (además pegué varias salidas de pytest y de errores de sangría)
- **Código recibido:** en `tests/caracterizacion/test_reservar.py`: `test_hora_ocupada_asigna_el_siguiente_profesional` (corrección de mi versión), las 5 filas del parametrize, `test_sin_profesionales_libres_devuelve_409`, `test_cardiologia_1000_y_1015_que_profesional_recibe_cada_una`, `test_telefono_con_espacios_se_normaliza_en_el_sms` y `test_texto_exacto_del_sms_de_confirmacion` (la primera prueba y el esqueleto parametrizado son de la guía; el comentario del Issue #10 es mío)
- **Dónde lo usé:** Parte E, paso E.2
- **Propósito:** fijar el comportamiento actual de la reserva antes de refactorizar
- **Qué hace:** cada prueba fija algo que la API hace hoy, esté bien o mal:
  - `test_hora_ocupada…` reserva dos veces la misma hora de cardiología y comprueba que la primera va a la Dra. Ferrer y la segunda al Dr. Molina.
  - Las filas del parametrize mandan datos malos (fecha mal escrita, en el pasado, teléfonos raros, faltan datos) y comprueban que vuelve un 422 con su mensaje y que no sale ningún SMS.
  - La del 409 llena todos los huecos y comprueba que ya no se puede reservar.
  - La de 10:00 y 10:15 deja escrito el fallo del Issue #10: las dos citas van a la misma profesional aunque se pisan.
  - Las dos últimas comprueban que el teléfono llega al SMS sin espacios y que el texto del mensaje es exactamente el que es.
- **Evidencia de ejecución:** pytest 12 passed; E6_20261213T164742Z.txt; Issue #10

## Entrada 6 · Parte E.3 y E.4: horario, cancelación e historial
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  (pegué las salidas de pytest de test_reservar.py y de test_horario.py)
- **Código recibido:** `tests/caracterizacion/test_horario.py` y `tests/caracterizacion/test_cancelar_historial.py` completos
- **Dónde lo usé:** Parte E, pasos E.3 y E.4
- **Propósito:** aplicar partición de equivalencia y valores límite al horario y caracterizar cancelación, historial y especialidades
- **Qué hace:**
  - `test_horario.py` prueba las horas justo en los bordes: 07:45 y 19:45 se rechazan, mientras que 08:00, 08:15, 19:15 y 19:30 se aceptan. A eso suma una hora normal (12:00) y otra que no cae en cuarto de hora (10:10). También comprueba que el fin de semana se rechaza y que una cita de cardiología a las 19:30 se acepta aunque acabe a las 20:15.
  - `test_cancelar_historial.py` comprueba que cancelar con tiempo da 204 y manda SMS, que cancelar dos veces da 409 y que una cita que no existe da 404. Además comprueba que al cancelar se libera el hueco, que el historial sale ordenado y con estado, que un paciente sin citas recibe una lista vacía y que `/especialidades` devuelve la duración de cada una.
- **Evidencia de ejecución:** pytest 10 passed y 7 passed; E6_20261213T164742Z.txt

## Entrada 7 · Parte E.5: corrección de la inyección SQL
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  (pegué la salida de la E7a en rojo y el grep de `historial`)
- **Código recibido:**
  ```bash
  sed -i "182s/.*/                    \" WHERE telefono = :t ORDER BY inicio\"/" src/citas_api/servicio_citas.py
  sed -i '183s/)$/),\n                {"t": tel},/' src/citas_api/servicio_citas.py
  ```
  (la prueba `test_seguridad.py` es la de la guía)
- **Dónde lo usé:** Parte E, paso E.5, src/citas_api/servicio_citas.py
- **Propósito:** parametrizar la consulta del historial
- **Qué hace:** el primer `sed` reescribe la línea 182: quita el f-string que pegaba el teléfono dentro del SQL y en su lugar pone `:t`. El segundo añade debajo `{"t": tel}` como segundo argumento de `execute`. Así el teléfono viaja aparte y la base de datos lo trata siempre como un valor, nunca como parte de la consulta, aunque venga con comillas.
- **Evidencia de ejecución:** E7a_20261213T164652Z.txt (rojo), E7b_20261213T164742Z.txt (verde), PR #12

## Entrada 8 · Parte G: refactorización a puertos y adaptadores
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  (pegué el contenido de servicio_citas.py, dominio/agenda.py y main.py y las salidas de cada paso)
- **Código recibido:** (errores.py, modelos.py, puertos.py, ReservarCita, api/app.py y main.py son de la guía). De la IA:
  - `src/citas_api/aplicacion/citas.py`: clases `CancelarCita` y `ConsultarHistorial`
  - `src/citas_api/adaptadores/repositorio_sql.py`: `_cita`, `crear_esquema`, `citas_activas_de`, `obtener`, `actualizar`
  - `src/citas_api/adaptadores/notificador_smtp.py` y `src/citas_api/adaptadores/reloj_sistema.py`
  - los `__init__.py` de `aplicacion/`, `adaptadores/` y `api/`
- **Dónde lo usé:** Parte G, pasos G.2 a G.6
- **Propósito:** sustituir ServicioCitas sin cambiar el comportamiento
- **Qué hace:** es lo mismo que hacía `ServicioCitas`, pero repartido.
  - `CancelarCita` busca la cita, mira con el reloj si todavía se puede cancelar, la marca como cancelada y avisa por SMS. `ConsultarHistorial` limpia el teléfono y le pide las citas al repositorio.
  - En `repositorio_sql.py` está todo lo que toca PostgreSQL: `crear_esquema` crea las tablas y mete los profesionales si está vacía, `citas_activas_de` saca las citas activas de un profesional, `obtener` busca una cita por id, `actualizar` guarda los cambios y `_cita` convierte una fila de la base de datos en un objeto `Cita`.
  - `notificador_smtp.py` manda el SMS como correo a la pasarela, y `reloj_sistema.py` solo devuelve la hora real.
  - Los `__init__.py` solo están para que Python trate esas carpetas como paquetes.
- **Evidencia de ejecución:** E9_20261213T165255Z.txt (31 passed sin servicio_citas.py), PR #13

## Entrada 9 · Parte G.7: pruebas unitarias con dobles
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  (pegué la salida del G.5, G.6 y de la E9)
- **Código recibido:** `tests/unit/test_casos_de_uso.py` (salvo las dos pruebas de ejemplo de la guía) y `tests/unit/test_api.py` completos (`tests/unit/dobles.py` es de la guía)
- **Dónde lo usé:** Parte G, paso G.7
- **Propósito:** probar los casos de uso sin Docker, incluida la regla de 24 horas con valores límite
- **Qué hace:**
  - `test_casos_de_uso.py` prueba los casos de uso con los dobles: un repositorio en memoria, un notificador espía y un reloj parado en la hora que yo quiero. Comprueba que se asigna el primer profesional libre y se avisa, que la segunda reserva a la misma hora va al siguiente, que sin hueco da error y no se manda nada, y que «en el pasado» depende del reloj y no de la hora real. También cubre que no se puede cancelar una cita inexistente ni una pasada, prueba la regla de las 24 horas justo en el borde (24h01, 24h00 y 23h59) y comprueba que el historial quita los espacios.
  - `test_api.py` levanta la API con esos mismos dobles y comprueba que los errores se traducen bien a 404 y 422 y que una reserva correcta da 201.
  - Todo corre en menos de medio segundo y sin Docker.
- **Evidencia de ejecución:** E10a_20261213T165553Z.txt, E10b_20261213T165614Z.txt (13 passed con Docker parado), PR #14

## Entrada 10 · Parte H: prueba de fuego de la arquitectura
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  (pegué la salida del PR #14 y de lint-imports)
- **Código recibido:**
  ```bash
  sed -i '1a import smtplib  # prueba de fuego\nfrom sqlalchemy import text  # prueba de fuego' src/citas_api/dominio/modelos.py
  ```
  (la configuración de import-linter es la de la guía)
- **Dónde lo usé:** Parte H, paso H.2
- **Propósito:** romper la arquitectura a propósito y volver a dejarla en verde
- **Qué hace:** mete dos imports prohibidos, `smtplib` y `sqlalchemy`, al principio de `dominio/modelos.py`. El dominio no puede conocer ninguno de los dos, así que `lint-imports` tiene que saltar, y saltó: rompió dos contratos, uno de ellos por la dependencia indirecta desde `aplicacion`. Después lo dejé como estaba con `git restore`.
- **Evidencia de ejecución:** E11a y E11b (20261213T165732Z), PR #15

## Entrada 11 · Parte I: gates G0 a G3
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  - Entonces el secreto es antoniorep7 y el siguiente en gh secret list pongo antoniorep7_reservasalud?
  - antes de seguir, pasame el enlace a esto 2) G3: endurece la regla (navegador) (…)
  - No estan las opciones que G3 requieres: (…lista de reglas del ruleset…)
  - pasame los enlaces para pusionar los pr
  - (además pegué salidas de pre-commit, gh pr checks, Trivy, SonarQube y gh api)
- **Código recibido:**
  ```bash
  ORG=$(curl -s "https://sonarcloud.io/api/components/show?component=antoniorep7_reservasalud" | python3 -c "import sys,json; print(json.load(sys.stdin)['component']['organization'])")
  sed -i "s/^sonar.organization=.*/sonar.organization=$ORG/" sonar-project.properties
  ```
  ```
  # .gitleaksignore
  # Falso positivo revisado: sonar.projectKey es un identificador público del proyecto,
  # no un secreto (el token va en el secreto SONAR_TOKEN de GitHub).
  sonar-project.properties:generic-api-key:3
  ```
  ```bash
  sed -i 's/@VUESTRO-USUARIO/@antoniorep7/g; s/@USUARIO-REVISOR/@antoniorep17/g' .github/CODEOWNERS
  sed -i '1a from sqlalchemy import text  # noqa: F401' src/citas_api/dominio/modelos.py
  sed -i "s/\" estado FROM citas WHERE telefono = :t ORDER BY inicio\"/f\" estado FROM citas WHERE telefono = '{telefono}' ORDER BY inicio\"/" src/citas_api/adaptadores/repositorio_sql.py
  ```
  (pre-commit, workflow, regla de Semgrep y orden de eliminar python-multipart son de la guía)
- **Dónde lo usé:** Parte I, pasos I.2 a I.6
- **Propósito:** configurar SonarQube desde CI, gestionar un falso positivo de Gitleaks, activar CODEOWNERS y provocar los fallos de G0, G1 y G3
- **Qué hace:**
  - La línea del `ORG` le pregunta a SonarCloud a qué organización pertenece el proyecto, y el `sed` la escribe en `sonar-project.properties`, donde yo había dejado `TU_ORG`.
  - El `.gitleaksignore` le dice a Gitleaks que ignore solo ese hallazgo concreto (por su fingerprint), porque `projectKey` es un nombre público y no un secreto. La regla sigue activa para todo lo demás.
  - El `sed` de CODEOWNERS pone mi usuario y el de mi revisor donde estaban los marcadores.
  - Los dos últimos son pruebas de fuego. El del `# noqa: F401` mete un import prohibido que Ruff no borra, para que sea import-linter quien pare el commit; sin el `noqa`, Ruff lo quitaba antes. El de `repositorio_sql.py` vuelve a montar la consulta con un f-string, para comprobar que Semgrep bloquea el PR (el #17, que cerré sin fusionar).
- **Evidencia de ejecución:** E12a, E12b (20261213T172612Z), E13a, E13b, E14a, E14b, E14c; PR #16 y #18

## Entrada 12 · Parte F: revisión del código heredado hecha por la IA
- **Herramienta:** Claude (Anthropic), en un chat
- **Prompt (literal, copiado tal cual; es la instrucción de la guía):**
  Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request.
  Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja)
  y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.
  (adjunté `cat -n` de src/citas_api/servicio_citas.py en la etiqueta lab2-inicio)
- **Código recibido:** no aplica; la revisión completa está en docs/evidencias/lab2/E8_revision-ia.md
- **Dónde lo usé:** Parte F, E8 y auditoría en docs/revision-estructural.md
- **Propósito:** obtener la revisión de una IA para auditarla
- **Qué hace:** devuelve 23 comentarios sobre `servicio_citas.py`, cada uno con su línea, el principio que incumple, la gravedad y una propuesta, agrupados en seguridad, diseño, corrección, pruebas y estilo. No los di por buenos sin más: comprobé cada uno con tests, `curl` o leyendo el código, y el resultado está en la auditoría de `revision-estructural.md`.
- **Evidencia de ejecución:** E8_revision-ia.md y la tabla de auditoría (PR #21)

## Entrada 13 · Revisión de mi documentación por la IA (Partes D y F)
- **Herramienta:** Claude (Anthropic)
- **Prompt (literal, copiado tal cual):**
  - Hagamos la parte D
  - Compruebalos que esten bien
  - Te pase los archivos sin actualizar, te los paso otra vez
  - Ahora mejor?
  - Quiero hacer b, pasame el comando para que se cambien automaticamente
  - Y si no lo cambio, supone una gran diferencia?
  - Ya estaban hechos, echales un vistazo
  - Ya deberia de estar, compruebalo
  - Esto donde Después, si ya has cambiado las etiquetas de la auditoría a Correcto / Discutible / Alucinación (…)
- **Código recibido:**
  ```bash
  sed -i 's/| Acierto |/| Correcto |/' docs/revision-estructural.md   # y las otras cuatro sustituciones de etiquetas
  ```
  La IA no redactó texto del plan, de las ADR ni de la revisión estructural: me dio una guía de preguntas por sección (guia-parte-D.md) y revisó lo que yo escribí.
- **Dónde lo usé:** docs/quality/PLAN-ACS.md, docs/adr/0001-0003, docs/revision-estructural.md
- **Propósito:** revisar mi documentación contra la guía y la rúbrica
- **Qué hace:** el `sed` cambia en la tabla de auditoría las etiquetas que yo había puesto por las tres que pide la guía: Correcto, Discutible y Alucinación. En el resto de esta sesión la IA me fue diciendo qué faltaba en cada documento según la rúbrica.
- **Evidencia de ejecución:** PR #19, #20 y #21; verificar_lab2.sh con 31 OK
