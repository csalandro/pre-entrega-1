# spec-05 · La cadena y los reintentos (`chain.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambia el profesor) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 5 · **Archivos que toca:** `chain.py`

## Qué se hace

Armamos la cadena completa `prompt | extractor` con hasta 3 intentos por si el modelo completa mal el formulario, y la función principal `process_text()`: recibe un texto, llama a la cadena de forma async, escribe un log de éxito o de error y devuelve `None` si todo falla (así el programa no se cae).

## Nombres que se usan

- `chain.py` → `crear_cadena(extractor=None)` (un extractor opcional → la cadena)
- `chain.py` → `async process_text(texto, cadena=None)` (un texto → `AnalisisTecnico` o `None` si falla)

## Criterios de aceptación

- [x] `crear_cadena(extractor=None)`: si no le pasan extractor, usa `crear_extractor()`; devuelve `prompt | extractor.with_retry(stop_after_attempt=3)` (hasta 3 intentos si falla la validación del formulario).
- [x] `process_text(texto, cadena=None)`: es `async`, si no le pasan cadena usa `crear_cadena()` y llama con `await cadena.ainvoke({"texto": texto})`.
- [x] Si la cadena funciona: escribe un log de éxito (con `logging`, visible en consola) y devuelve el `AnalisisTecnico`.
- [x] Si la cadena falla (validación después de 3 intentos, API key inválida, sin crédito o sin internet): atrapa la excepción, escribe un log de error y devuelve `None` sin romper el programa.
- [x] La cadena se puede probar con un extractor falso pasado como parámetro (sin gastar tokens).
- [x] La verificación del paso (con `LLM_PROVIDER=mock` para no gastar tokens):
  `$env:LLM_PROVIDER="mock"; python -c "import asyncio; from chain import process_text; print(asyncio.run(process_text('Redis no responde')))"`
  → muestra un `AnalisisTecnico`.
- [x] Además se comprueba a mano, con un extractor falso que falla las 2 primeras veces y después anda, que la cadena reintenta y devuelve el resultado; y con uno que falla siempre, que `process_text()` devuelve `None`.
- [x] El código nuevo tiene comentarios cortos y docstrings de una línea por función (`AGENTS.md`).
- [x] No se hace `git commit` ni `git push`.

## Fuera de este paso

- `main.py` (Paso 6) y los tests en `tests/test_chain.py` + `pytest.ini` (Paso 7).
- Actualizar `README.md` (Paso 8).
- Tocar `schemas.py`, `config.py` o los archivos de la pre-entrega 1.

## Commit sugerido

```bash
git add chain.py specs/spec-05.md PLAN.md
git commit -m "feat: armar la cadena con reintentos y process_text (spec-05)"
```

Se agrega `crear_cadena()` con `with_retry(stop_after_attempt=3)` y `process_text()` async con logs de éxito/error que devuelve `None` si todo falla.
