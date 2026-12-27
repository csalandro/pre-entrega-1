# spec-07 · Los tests (`tests/` y `pytest.ini`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambia el profesor) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 7 · **Archivos que toca:** `tests/test_chain.py` (nuevo), `tests/__init__.py` (nuevo), `pytest.ini` (nuevo) y borra `tests/test_llm.py`

## Qué se hace

Escribimos un test por cada caso de prueba de `SPEC.md`, usando modelos falsos (nunca gastan tokens). También agregamos `pytest.ini` para que pytest encuentre el código del proyecto y borramos el test viejo de la pre-entrega 1, que importa archivos que ya no existen.

## Nombres que se usan

- `tests/test_chain.py` → `test_devuelve_un_analisis_valido` (caso 1 de `SPEC.md`)
- `tests/test_chain.py` → `test_reintenta_si_el_formulario_viene_mal` (caso 2 de `SPEC.md`)
- `tests/test_chain.py` → `test_si_siempre_falla_devuelve_none` (caso 3 de `SPEC.md`)

## Criterios de aceptación

- [x] `tests/__init__.py` existe y está vacío (le dice a Python que `tests` es una carpeta de código).
- [x] `pytest.ini` tiene `[pytest]` con `pythonpath = .`.
- [x] Se borra `tests/test_llm.py` (el test viejo de la pre-entrega 1).
- [x] `tests/test_chain.py` tiene exactamente los 3 tests con los nombres de la tabla:
  - `test_devuelve_un_analisis_valido`: con un extractor falso que devuelve un `AnalisisTecnico`, `process_text` devuelve un `AnalisisTecnico` con al menos una tecnología.
  - `test_reintenta_si_el_formulario_viene_mal`: con un extractor falso que falla la primera vez y la segunda anda, la cadena reintenta y devuelve el resultado.
  - `test_si_siempre_falla_devuelve_none`: con un extractor falso que falla siempre, `process_text` devuelve `None` sin romperse.
- [x] Los tests usan modelos falsos (`RunnableLambda`) pasados a `crear_cadena(...)` y `process_text(..., cadena)`: no piden API key ni gastan tokens.
- [x] Los tests son funciones comunes (no `async`) que llaman a `asyncio.run(...)`; no hace falta instalar `pytest-asyncio`.
- [x] La verificación del paso: `python -m pytest -v` → `3 passed`.
- [x] `tests/test_chain.py` tiene docstring arriba y un comentario corto por test (`AGENTS.md`).
- [x] No se hace `git commit` ni `git push`.

## Fuera de este paso

- Actualizar `README.md` (Paso 8).
- Tocar `chain.py`, `schemas.py`, `main.py` o `config.py` (si un test falla por un bug del código, se avisa para corregirlo en su paso).

## Commit sugerido

```bash
git add tests/__init__.py tests/test_chain.py tests/test_llm.py pytest.ini specs/spec-07.md PLAN.md
git commit -m "test: agregar tests de la cadena con modelos falsos (spec-07)"
```

Se agregan los 3 tests de `SPEC.md` con extractores falsos, `pytest.ini` con `pythonpath = .` y `tests/__init__.py`. Se borra `tests/test_llm.py`, el test viejo de la pre-entrega 1.
