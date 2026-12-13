Herramienta: Claude (Anthropic) · Fecha: 2026-12-13 · Revisión hecha en un chat (no en el PR) · Archivo revisado: src/citas_api/servicio_citas.py en la etiqueta lab2-inicio

# Revisión de código · `servicio_citas.py` (citas-api 0.9)

**Resumen.** El archivo funciona, pero concentra en una sola clase la validación, la persistencia, la asignación de profesionales, el envío de SMS y la traducción a HTTP. Tiene una vulnerabilidad de inyección SQL, un defecto funcional en la detección de solapes y dependencias creadas dentro de la clase que impiden probarla sin infraestructura real. Recomiendo no fusionar hasta resolver los comentarios de gravedad alta.

## Seguridad

**1. Líneas 180-183 · Inyección SQL (OWASP A03, CWE-89) · Gravedad: alta**
La consulta de `historial` interpola el teléfono con un f-string: `f" WHERE telefono = '{tel}' ..."`. Un valor como `x' OR '1'='1` devuelve las citas de todos los pacientes (datos de salud, categoría especial del RGPD).
*Propuesta:* texto fijo con parámetro con nombre, como el resto del archivo: `text("... WHERE telefono = :t ORDER BY inicio"), {"t": tel}`.

**2. Líneas 31-34 · Credenciales en el código (CWE-798) · Gravedad: media**
La URL por defecto lleva usuario y contraseña de la base de datos (`reservasalud:reservasalud`). Si la variable de entorno falta en producción, el servicio arranca con credenciales conocidas en lugar de fallar.
*Propuesta:* no dar valor por defecto en producción (`os.environ["DATABASE_URL"]`) y dejar el valor de desarrollo en `compose.yaml` o en un `.env` no versionado.

**3. Líneas 131 y 172 · SMTP sin cifrado · Gravedad: baja (en este contexto)**
La conexión con la pasarela no usa `starttls()`. En local con Mailpit da igual, pero en producción el contenido del SMS (especialidad y fecha de una cita médica) viajaría en claro.
*Propuesta:* activar STARTTLS en producción mediante configuración.

**4. Líneas 74 · Validación de teléfono demasiado permisiva · Gravedad: baja**
`tel.lstrip("+")` elimina todos los `+` iniciales, así que `"++600111222"` se acepta como válido.
*Propuesta:* comprobar con una expresión regular explícita, p. ej. `^\+?\d{9,15}$`.

## Diseño (SOLID)

**5. Líneas 29-201 · Responsabilidad única (SRP) · Gravedad: alta**
`ServicioCitas` valida datos, crea el esquema, decide la asignación, guarda en PostgreSQL, envía SMS y lanza errores HTTP. Tiene al menos cinco motivos distintos para cambiar.
*Propuesta:* separar dominio (reglas), casos de uso (orquestación) y adaptadores (BD, SMTP), por ejemplo con puertos y adaptadores.

**6. Líneas 35, 131 y 172 · Inversión de dependencias (DIP) · Gravedad: alta**
La clase crea sus propias dependencias (`create_engine`, `smtplib.SMTP`). No se pueden sustituir en una prueba sin parchear módulos.
*Propuesta:* recibir el repositorio y el notificador por el constructor, definidos como interfaces (`Protocol`).

**7. Líneas 80, 153 y 155 · Dependencia oculta del reloj · Gravedad: media**
`datetime.now()` dentro de la lógica hace que el resultado dependa de cuándo se ejecuta: la regla de las 24 horas no se puede probar de forma determinista. Además, `cancelar` llama dos veces a `now()` (153 y 155) y las dos comparaciones usan instantes distintos.
*Propuesta:* inyectar un reloj (`Reloj.ahora()`) y leer la hora una sola vez por operación.

**8. Líneas 70-111 y 150-157 · La lógica de negocio conoce HTTP · Gravedad: media**
Las reglas lanzan `HTTPException` con códigos de estado. El dominio queda atado a FastAPI y no se puede reutilizar fuera de HTTP (por ejemplo, desde una cola o un CLI).
*Propuesta:* excepciones de dominio propias (`DatosNoValidos`, `SinDisponibilidad`…) traducidas a HTTP en la capa de API.

**9. Líneas 15 y 88-91 · Dos fuentes de verdad para la duración (OCP / DRY) · Gravedad: media**
`DURACIONES` dice que cardiología dura 45 minutos, pero `reservar` vuelve a codificarlo con `if esp == "cardiologia"`. Si se añade una especialidad de 60 minutos, el diccionario y el `if` divergen.
*Propuesta:* `fin = inicio + timedelta(minutes=DURACIONES[esp])`.

**10. Líneas 122-133 y 163-174 · Código duplicado al enviar SMS (DRY) · Gravedad: media**
La construcción del `EmailMessage` y el envío están copiados en `reservar` y `cancelar`.
*Propuesta:* un único método o adaptador `enviar(telefono, asunto, texto)`.

## Corrección y robustez

**11. Líneas 100-106 · La disponibilidad solo compara la hora de inicio · Gravedad: alta**
Un profesional se considera ocupado solo si ya tiene una cita que empieza exactamente a la misma hora (`inicio = :i`). Una cita de cardiología a las 10:00 (hasta las 10:45) no impide asignar al mismo profesional otra a las 10:15: se solapan.
*Propuesta:* comprobar solape de intervalos: `inicio < :fin AND fin > :inicio`.

**12. Líneas 93-119 · Condición de carrera en la reserva · Gravedad: alta**
Dos peticiones simultáneas pueden comprobar «libre» a la vez y asignar el mismo profesional a la misma hora; no hay bloqueo ni restricción única en la tabla.
*Propuesta:* restricción `UNIQUE`/exclusión en `citas` o `SELECT ... FOR UPDATE` sobre el profesional.

**13. Líneas 119-133 · SMS enviado fuera de la transacción · Gravedad: media**
Si el servidor SMTP falla, la cita ya está guardada pero el cliente recibe un error 500 y puede reintentar, creando una cita duplicada.
*Propuesta:* capturar el fallo de envío y registrarlo (o encolarlo) sin romper la respuesta, o usar un patrón outbox.

**14. Líneas 131-133 y 172-174 · La conexión SMTP no se cierra si falla el envío · Gravedad: media**
Si `send_message` lanza una excepción, `s.quit()` nunca se ejecuta.
*Propuesta:* `with smtplib.SMTP(...) as smtp: smtp.send_message(msg)`.

**15. Línea 86 · Citas que terminan fuera de horario · Gravedad: media**
Se valida solo el inicio (≤ 19:30). Una cita de cardiología a las 19:30 termina a las 20:15.
*Propuesta:* validar también que `fin` no supere la hora de cierre, si esa es la regla de negocio.

**16. Líneas 77-80 · Fechas sin zona horaria · Gravedad: media**
`fromisoformat` acepta fechas con o sin zona; si llega una con zona, la comparación con `datetime.now()` (sin zona) lanza `TypeError` y la API responde 500.
*Propuesta:* normalizar a una zona (p. ej. `Europe/Madrid`) o rechazar fechas con zona de forma explícita.

**17. Línea 38 · DDL en el constructor · Gravedad: media**
Crear tablas e insertar profesionales cada vez que se instancia el servicio mezcla migraciones con la lógica y complica las pruebas.
*Propuesta:* mover el esquema a migraciones (p. ej. Alembic) o a un paso de arranque separado.

**18. Líneas 186-190 · Consultas N+1 en el historial · Gravedad: baja**
Se hace una consulta por cita para obtener el nombre del profesional.
*Propuesta:* un `JOIN` con `profesionales` en la consulta principal.

## Pruebas

**19. Todo el archivo · Sin pruebas automáticas · Gravedad: alta**
No hay pruebas que fijen el comportamiento actual, así que cualquier cambio (incluidas las propuestas anteriores) es arriesgado.
*Propuesta:* antes de refactorizar, pruebas de caracterización de `reservar`, `cancelar` e `historial`, incluidas fronteras del horario (07:45, 08:00, 19:30, 19:45) y la regla de 24 horas con un reloj controlado.

**20. Línea 67 · Complejidad alta en `reservar` · Gravedad: media**
La función mezcla ocho validaciones, la asignación y el envío; su complejidad ciclomática es elevada y necesita muchos casos de prueba para cubrir todos los caminos.
*Propuesta:* extraer la validación a una función pura y la asignación a otra.

## Estilo

**21. Línea 79 · `raise` sin encadenar la excepción original · Gravedad: baja**
Dentro de `except ValueError`, el `raise HTTPException(...)` pierde el contexto del error original (regla B904 de Ruff/flake8-bugbear).
*Propuesta:* `raise ... from exc` o `from None`.

**22. Líneas 117-118 · Formato inconsistente · Gravedad: baja**
El diccionario de parámetros está partido a mano en dos líneas, distinto del resto del archivo.
*Propuesta:* aplicar `ruff format`.

**23. Línea 67 · Parámetro sin tipo (`datos`) · Gravedad: baja**
`reservar(self, datos)` recibe un diccionario sin tipo; no se sabe qué claves espera sin leer el cuerpo.
*Propuesta:* anotar los parámetros (`paciente: str, telefono: str, ...`) o recibir un modelo tipado.
