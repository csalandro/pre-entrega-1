# spec-06 · El ejemplo (`main.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambia el profesor) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 6 · **Archivos que toca:** `main.py`

## Qué se hace

Reemplazamos `main.py` por un ejemplo que se puede correr: toma un log de error de ejemplo, se lo pasa a `process_text()` y muestra el resultado como JSON con los 3 campos. Si `process_text()` devuelve `None`, muestra un mensaje claro en vez de romperse.

## Nombres que se usan

- `main.py` → `async main()` (analiza un log e imprime el JSON)
- `chain.py` → `process_text()` (ya existe del Paso 5)

## Criterios de aceptación

- [x] `main.py` importa `asyncio` y `process_text` de `chain`, y define `async def main()`.
- [x] `main()` analiza un texto de ejemplo (un log de error con tecnologías, parecido al de `SPEC.md`) con `resultado = await process_text(texto)`.
- [x] Si hay resultado, lo imprime como JSON válido con los 3 campos: `tecnologias`, `nivel_de_criticidad` y `resumen_tecnico` (por ejemplo con `resultado.model_dump_json(indent=2)`).
- [x] Si `resultado` es `None`, imprime un mensaje claro (por ejemplo "No se pudo analizar el texto.") sin romperse.
- [x] Al final del archivo, `if __name__ == "__main__": asyncio.run(main())` para poder correrlo con `python main.py`.
- [x] La verificación del paso (con `LLM_PROVIDER=mock` para no gastar tokens):
  `$env:LLM_PROVIDER="mock"; python main.py`
  → muestra un JSON con `tecnologias`, `nivel_de_criticidad` y `resumen_tecnico`.
- [x] El archivo tiene su docstring arriba, un comentario por bloque y el docstring de una línea en `main()` (`AGENTS.md`).
- [x] No se hace `git commit` ni `git push`.

## Fuera de este paso

- Los tests (`tests/test_chain.py`, `tests/__init__.py` y `pytest.ini`, Paso 7).
- Actualizar `README.md` (Paso 8).
- Tocar `chain.py`, `schemas.py` o `config.py`.

## Commit sugerido

```bash
git add main.py specs/spec-06.md PLAN.md
git commit -m "feat: agregar ejemplo en main que analiza un log e imprime JSON (spec-06)"
```

Se reemplaza `main.py` por `async main()` que llama a `process_text()` con un log de error de ejemplo e imprime el `AnalisisTecnico` como JSON, con aviso si devuelve `None`.
