# Revisión estructural de servicio_citas.py (lab2-inicio)

## 1. Mi revisión: SOLID y code smells

| Smell o principio | Dónde (línea) | Severidad | Comentario con Conventional Comments |
|---|---|---|---|
| SRP: clase Dios | `ServicioCitas`, 29–201 | Alta | **issue (blocking):** la clase valida, guarda en PostgreSQL, manda SMS y decide los códigos HTTP. Tiene cuatro motivos para cambiar, y por eso acumula 10 de los commits del repo (E5). Hay que separarla en dominio, casos de uso y adaptadores (ADR-0001). |
| Inyección SQL | `historial`, 182 | Alta | **issue (blocking, security):** el teléfono entra en la consulta con un f-string. Con `x' OR '1'='1` se ven las citas de todos los pacientes (C.5, E7a). Hay que usar `:t` como parámetro. |
| Método largo y complejo | `reservar`, 67–141 | Alta | **issue (blocking):** 75 líneas y V(G) = 13 (E5). Mezcla 8 validaciones, la búsqueda de profesional, el INSERT y el SMS. Hay que sacar la validación al dominio y el resto a un caso de uso. |
| DIP: dependencias creadas dentro | `__init__`, 30–38 | Alta | **issue (blocking):** el constructor lee variables de entorno, crea el `engine` y además crea las tablas. Como `main.py` lo instancia al importarse, no se puede probar nada sin PostgreSQL levantado. Las dependencias deberían llegar por el constructor. |
| Lógica de solape incompleta | `reservar`, 102–103 | Alta | **issue (blocking):** solo comprueba si otra cita empieza a la misma hora (`inicio = :i`). Una de cardiología a las 10:00 dura hasta las 10:45, pero otra a las 10:15 se le asigna a la misma profesional. Está fijado en `test_cardiologia_1000_y_1015…` y abierto en el Issue #10. |
| Reloj oculto | 80, 153 y 155 | Media | **issue (non-blocking):** `datetime.now()` está metido en la lógica, así que los tests dependen de la hora a la que se ejecuten. En `cancelar` se llama dos veces seguidas y puede dar dos horas distintas. Hay que inyectar un reloj. |
| Conocimiento duplicado (OCP) | `DURACIONES`, 15, y el `if`, 88–91 | Media | **issue (non-blocking):** la duración está en el diccionario y otra vez escrita a mano en el `if esp == "cardiologia"`. Para añadir una especialidad hay que tocar los dos sitios. Basta con `fin = inicio + timedelta(minutes=DURACIONES[esp])`. |
| HTTP dentro de la lógica | 70–157 (13 `raise HTTPException`) | Media | **issue (non-blocking):** el servicio decide si algo es un 422, un 409 o un 404. Eso es cosa de la capa HTTP. Debería lanzar errores de negocio y que la API los traduzca. |
| Validación de hora incompleta | `reservar`, 84 | Media | **issue (non-blocking):** comprueba `minute % 15` y `second`, pero no `microsecond`, así que una hora como `10:00:00.500` se acepta. Como la comparación de la línea 103 es por igualdad exacta, esa cita no chocaría con otra a las 10:00 y la misma profesional podría acabar con dos citas a la misma hora. Hay que rechazar los microsegundos o truncarlos antes de validar. |
| Historial sin normalizar el «+» | `historial`, 177 | Media | **issue (non-blocking):** `reservar` guarda el teléfono con los `+` que traiga, y `historial` solo quita espacios. Una cita reservada con `++600111222` no aparece al consultar `600111222` (comprobado: `GET /pacientes/600111222/citas` devuelve `[]`). La normalización debería ser una sola función usada en los dos sitios. |
| Código duplicado | SMS en 122–133 y 163–174 | Media | **suggestion (non-blocking):** el envío de SMS está copiado en `reservar` y `cancelar`. Conviene extraerlo a un notificador, que de paso se puede sustituir por un espía en los tests. |
| SMS fuera de la transacción | 131–133 y 172–174 | Media | **question:** si el SMTP falla, la cita ya está guardada pero el cliente recibe un 500 y puede volver a intentarlo, con lo que se duplica la reserva. ¿Queremos eso? Además, la conexión va sin STARTTLS (Sonar `python:S5332`). |
| Contraseña por defecto | 33 | Media | **issue (non-blocking):** la URL de la base de datos lleva usuario y contraseña escritos en el código (Sonar `secrets:S6698`). En producción no debería haber valor por defecto. |
| Consultas N+1 | `historial`, 186–190 | Baja | **suggestion (non-blocking):** hace una consulta extra por cada cita para sacar el nombre del profesional. Se resuelve con un `JOIN`. |
| Excepción sin encadenar | 79 | Baja | **nitpick:** `raise HTTPException(...)` dentro de un `except` sin `from err` pierde la causa original (Ruff B904). |

## 2. Auditoría de la revisión de la IA (E8)

| Comentario de la IA (resumido) | Clasificación | Prueba que lo demuestra |
|---|---|---|
| 1. Inyección SQL en `historial` (alta) | Correcto | `GET /pacientes/x'%20OR%20'1'='1/citas` devolvió las 5 citas de la base de datos, incluidas la 1, la 3 y la 4, que no son de ese teléfono: el historial legítimo de `600111333` solo tenía la 2 y la 5. SonarQube la marca como `pythonsecurity:S3649` en la línea 179. El test de regresión pasó de rojo (E7a) a verde (E7b) al parametrizar la consulta, en el PR #12. |
| 11. La disponibilidad solo compara la hora de inicio (alta) | Correcto | `test_cardiologia_1000_y_1015_que_profesional_recibe_cada_una` pasa fijando que las dos citas van a la Dra. Lucía Ferrer, aunque se solapan 30 minutos. Abierto como Issue #10. Sigue igual tras la refactorización: `dominio/agenda.py` mantiene `a.inicio == b.inicio`. |
| 16. Una fecha con zona horaria da 500 (media) | Correcto | `POST /citas` con `"inicio":"2026-12-21T10:00:00+01:00"` devuelve 500, y el log muestra `TypeError: can't compare offset-naive and offset-aware datetimes`. Falla antes del INSERT: el historial sigue vacío. |
| 4. Se acepta un teléfono con dos «+» (baja) | Correcto | `POST /citas` con `"telefono":"++600111222"` devuelve 201, y luego `GET /pacientes/600111222/citas` devuelve `[]`. No es solo una validación laxa: el paciente pierde de vista su cita. Yo la subiría a media. |
| 15. Citas que terminan fuera de horario (media) | Discutible | `test_cardiologia_a_las_1930_termina_a_las_2015_y_se_acepta` pasa: una cita a las 19:30 termina a las 20:15. Pero el commit `hotfix horario hasta 19:30` sugiere que 19:30 es la última hora de inicio a propósito. Depende de la regla de negocio, y la propia IA lo deja en condicional. |
| 12. Condición de carrera en la reserva (alta) | Discutible | El esquema de `crear_tablas` (líneas 51-56) no tiene ninguna restricción `UNIQUE` sobre profesional e inicio, así que nada en la base de datos lo impide. Pero no lo hemos provocado con peticiones simultáneas, y ninguna evidencia lo muestra. No lo damos por confirmado. |
| 17. DDL en el constructor, inserta profesionales cada vez (media) | Alucinación | Lo de crear tablas en el constructor es cierto (línea 38). Lo de insertar profesionales cada vez, no: las líneas 59-60 solo insertan si la tabla está vacía (`if n == 0`). El problema de fondo existe, pero el detalle está mal descrito. |
| 19. Sin pruebas automáticas (alta) | Alucinación | En `lab2-inicio` ya existía `tests/caracterizacion/test_ejemplo_reservar.py`, y `verificar_lab2.sh` contaba 1 función de caracterización al empezar. Lo correcto es que no había una red de pruebas suficiente, no que no hubiera ninguna. La propuesta sí acierta: es justo lo que hicimos en la Parte E (30 pruebas, E6). |

## 3. Comparación de las dos revisiones

La IA revisó más y más rápido. Dio 23 comentarios frente a mis 15, y casi todos mis hallazgos están también en su lista: SRP, inyección SQL, DIP, reloj oculto, HTTP en la lógica, duplicación de duraciones y de SMS, N+1 y B904. En lo estructural coincidimos casi por completo.

Encontró cosas que yo no había visto: la condición de carrera (12), la conexión SMTP que no se cierra si falla el envío (14), las citas que terminan después del cierre (15) y la falta de tipos en `reservar` (23).

Donde se queda corta es en comprobar lo que dice. Ninguno de sus comentarios viene con una prueba, y al verificarlos aparecen tres tipos de problema:

- **Gravedad mal calibrada.** El doble «+» (4) lo marca como baja, pero en la práctica deja al paciente sin ver su cita.
- **Detalles inexactos.** Dice que el constructor inserta profesionales cada vez (17) y que no hay pruebas (19). Las dos cosas son falsas tal como están escritas.
- **Afirmaciones sin demostrar.** La condición de carrera (12) es razonable, pero la marca como alta sin haberla reproducido.

Lo que aporta mi revisión es el contexto que no está en el fichero. La concentración de cambios y el bus factor salen de `git log` (E5), no del código. La complejidad de `reservar` está medida (V(G) = 13) en vez de calificada como «elevada». También vi algo que la IA no menciona: la validación de la hora ignora los microsegundos, lo que abre otra forma de dar dos citas a la misma profesional a la misma hora. Los hallazgos graves están atados a un test o a una petición real: el solape con el Issue #10, la inyección con E7a y E7b, y la zona horaria y el doble «+» con `curl`.

Conclusión: la IA sirve bien como primera pasada para no dejarse nada, pero su salida es una lista de hipótesis. Hay que comprobar cada una antes de tratarla como un defecto, y eso es lo que hemos hecho con las pruebas de caracterización y con las peticiones a la API.
