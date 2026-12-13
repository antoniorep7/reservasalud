# ADR-0001: Pasar citas-api a arquitectura hexagonal (puertos y adaptadores)

- Estado: aceptada
- Fecha: 2026-12-13
- Decisores: responsable de calidad de citas-api y equipo de desarrollo
- Evidencias: E4 (20261213T155414Z), E5 (20261213T155601Z)

## Contexto

Ahora mismo `src/citas_api/servicio_citas.py` lo hace todo: reglas de negocio, consultas con SQLAlchemy, envío de correo y SMS por SMTP y hasta las respuestas HTTP (lanza `HTTPException` directamente). Además llama a `datetime.now()` dentro de la lógica, así que el resultado depende de la hora a la que se ejecute.

Lo que medimos en la Parte C:

- Concentración de cambios (E5): `servicio_citas.py` lleva 10 commits y `main.py` solo 3. De esos 10, 8 son de Marta Ruiz y 2 de Óscar Lema. Si Marta no está, casi nadie conoce bien ese fichero.
- Complejidad (E5, Ruff `C901`): `reservar` tiene 13, `cancelar` 5, `crear_tablas` 3 e `historial` 2. `reservar` es claramente el punto más difícil de mantener.
- Sonar (E4): 431 líneas, 36 min de deuda, ratio del 0.3% (rating A), 0.0% de duplicación, 0 hotspots y 7 vulnerabilidades, entre ellas una inyección SQL en `historial`.

El rating A engaña. El ratio de deuda es bajo porque el código es pequeño, no porque esté bien organizado. Lo que de verdad nos frena es que, para probar una regla de negocio, hay que levantar PostgreSQL y Mailpit o fiarse de la hora del sistema.

## Opciones consideradas

1. Arquitectura hexagonal. Separar en `dominio` (modelos, errores, reglas y puertos como `Protocol`), `aplicacion` (casos de uso), `adaptadores` (SQLAlchemy, SMTP, reloj) y `api` (`app.py` y `main.py`), inyectando las dependencias desde una raíz de composición.
2. Capas clásicas (`api`, `servicio`, `repositorio`) sin invertir dependencias. Ordena el código, pero las capas internas seguirían creando o importando las implementaciones concretas, así que el problema para probar sigue ahí.
3. Dejarlo como está y probar solo de extremo a extremo, levantando los contenedores y lanzando peticiones HTTP. Es lo más barato hoy, pero cada prueba es lenta y frágil, y no ayuda a refactorizar `reservar`.

## Decisión

Nos quedamos con la opción 1. Es la única que nos deja probar los casos de uso en milisegundos con dobles (sin Docker y con un reloj fijo), saca HTTP del dominio y nos da una estructura que se puede comprobar automáticamente según vayamos añadiendo cosas en los próximos labs.

## Consecuencias

Lo que ganamos:
- El dominio y los casos de uso dejan de depender de FastAPI, SQLAlchemy, SMTP y `datetime.now()`. Se pueden probar con fakes, spies y stubs.
- `import-linter` vigila en G0 y G1 que nadie se salte la dirección de las dependencias.

Lo que pagamos:
- Pasamos de un fichero a varios módulos, y hay que mantener alineados los puertos, los adaptadores y la raíz de composición.
- Si empezamos a hacer excepciones a los contratos "solo esta vez", la arquitectura se irá degradando.

Cómo sabremos si nos hemos equivocado:
- Miramos la salida de `lint-imports` y si los tests unitarios corren sin Docker y siempre con el mismo resultado.
- Lo consideramos un fallo si `main` tiene algún contrato roto (`broken > 0`), o si algún test de casos de uso necesita un servicio externo o falla según la hora.
