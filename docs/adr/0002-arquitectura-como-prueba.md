# ADR-0002: Comprobar la arquitectura con contratos de import-linter

- **Estado:** aceptada
- **Fecha:** 2026-12-13
- **Decisores:** responsable de calidad de citas-api y equipo de desarrollo

## Contexto
Con la ADR-0001 partimos `citas-api` en cuatro paquetes: `api`, `adaptadores`, `aplicacion` y `dominio`. Hoy el código respeta esa separación, pero nada impide que mañana alguien importe SQLAlchemy desde el dominio para salir del paso. Ese tipo de atajo no rompe ningún test, así que pasaría sin que nadie se diera cuenta. Es justo lo que convirtió `servicio_citas.py` en un fichero que nadie quería tocar (E5).

Una revisión de código no basta: el revisor tendría que mirar cada `import` de cada PR, y la regla quedaría a merced de lo atento que esté ese día. Necesitamos que la arquitectura se compruebe sola, igual que el estilo o los tests.

Lo probamos antes de decidir. Metimos a propósito `import smtplib` y `from sqlalchemy import text` en `dominio/modelos.py`, y `lint-imports` rompió dos contratos (E11a). Detectó incluso la dependencia indirecta: `aplicacion.citas` importa `dominio.modelos`, que ahora importaba SQLAlchemy. Al quitar esos imports volvieron los tres contratos cumplidos (E11b).

## Opciones consideradas
1. **import-linter con contratos en `pyproject.toml`**, ejecutado en el pre-commit (G0) y en CI (G1). Un contrato `layers` fija el orden `api > adaptadores > aplicacion > dominio`. Dos contratos `forbidden` impiden que `dominio` importe frameworks o infraestructura (`fastapi`, `starlette`, `pydantic`, `sqlalchemy`, `psycopg`, `smtplib`, `httpx`) y que `aplicacion` hable con tecnología concreta.
2. **Reglas `banned-api` de Ruff** (`flake8-tidy-imports`). Ya usamos Ruff, pero esas reglas prohíben módulos en todo el proyecto o por fichero. No saben expresar capas, y para cubrir lo mismo habría que mantener una lista larga de excepciones por ruta.
3. **No hacer nada**: dejar la regla escrita en la ADR-0001 y confiar en la revisión de los PRs.

## Decisión
Elegimos la opción 1. Es la única que entiende capas y además ve las dependencias indirectas, que son las que se escapan en una revisión. Al estar en G0 y G1, el fallo aparece antes del commit y otra vez en el PR, aunque alguien se salte el hook local.

Hace falta `include_external_packages = true`. Sin esa línea, import-linter no incluye `fastapi` ni `sqlalchemy` en el grafo y se niega a evaluar los contratos `forbidden`.

## Consecuencias
- **Positivas:**
  - La arquitectura deja de ser una intención y pasa a ser una comprobación que bloquea (RC-2).
  - El mensaje de error dice qué módulo importa qué y por qué cadena, así que se arregla rápido.
  - Tarda menos de un segundo; nadie tiene excusa para saltárselo.
- **Negativas (lo que aceptamos pagar):**
  - Solo ve imports estáticos. Un `importlib.import_module` o un objeto de SQLAlchemy que llegue al dominio por un parámetro no lo detecta.
  - Si añadimos una librería de infraestructura nueva (por ejemplo, un cliente de colas), hay que acordarse de añadirla a `forbidden_modules`.
  - Los hooks de pre-commit se pisan entre sí. En la prueba de fuego de G0, Ruff borró el import sin usar antes de que import-linter llegara a verlo (primer intento de E12b). Hubo que añadir `# noqa: F401` para que la prueba demostrara lo que tenía que demostrar.
- **Cómo sabremos si nos equivocamos (indicador y umbral):**
  - **Indicador:** salida de `lint-imports` en `main` y número de excepciones (`ignore_imports`) en los contratos.
  - **Umbral de fallo:** cualquier contrato roto en `main` (`broken > 0`), o que necesitemos más de 2 excepciones para que pase. Eso significaría que las capas no encajan con el código real y habría que revisar la ADR-0001.
