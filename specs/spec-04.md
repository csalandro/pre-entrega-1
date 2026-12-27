# spec-04 · El modelo (`chain.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambia el profesor) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 4 · **Archivos que toca:** `chain.py`

## Qué se hace

Agregamos a `chain.py` el elegidor del modelo. Según `LLM_PROVIDER` del `.env` devuelve un modelo de OpenAI, uno de Anthropic o el extractor falso (`mock`, gratis y sin clave). El modelo siempre responde un `AnalisisTecnico` ya validado. Todavía no se arma la cadena ni se llama al modelo desde una función principal.

## Nombres que se usan

- `chain.py` → `crear_extractor()` (sin parámetros → modelo que responde un `AnalisisTecnico`)
- `chain.py` → `extractor_falso(mensajes)` (mensajes → siempre el mismo `AnalisisTecnico`)

## Criterios de aceptación

- [x] `extractor_falso(mensajes)` ignora los mensajes y devuelve siempre el mismo `AnalisisTecnico` válido (un objeto con `tecnologias`, `nivel_de_criticidad` y `resumen_tecnico`).
- [x] `crear_extractor()` lee `settings.llm_provider` (de `config.py`, que lee el `.env`):
  - `"openai"` → `ChatOpenAI` con `settings.openai_model` y `settings.openai_api_key`, con `with_structured_output(AnalisisTecnico)`.
  - `"anthropic"` → `ChatAnthropic` con `settings.anthropic_model` y `settings.anthropic_api_key`, con `with_structured_output(AnalisisTecnico)`.
  - `"mock"` → `RunnableLambda(extractor_falso)`.
  - cualquier otro valor → `ValueError` con un mensaje claro.
- [x] Las claves se leen siempre de `settings` (nunca escritas en el código).
- [x] La verificación del paso (con `LLM_PROVIDER=mock` para no gastar tokens):
  `$env:LLM_PROVIDER="mock"; python -c "from chain import crear_extractor; print(crear_extractor().invoke('hola'))"`
  → muestra un `AnalisisTecnico` (el mismo siempre) sin pedir API key ni internet.
- [x] El código nuevo tiene comentarios cortos y docstrings de una línea por función (`AGENTS.md`).
- [x] No se hace `git commit` ni `git push`.

## Fuera de este paso

- `crear_cadena()` y los reintentos (Paso 5).
- `process_text()` y el manejo de errores de API (Paso 5).
- Tocar `schemas.py`, `main.py`, `config.py` o los tests.

## Commit sugerido

```bash
git add chain.py specs/spec-04.md PLAN.md
git commit -m "feat: agregar el extractor segun LLM_PROVIDER (spec-04)"
```

Se agrega a `chain.py` `extractor_falso()` y `crear_extractor()`, que elige `ChatOpenAI`, `ChatAnthropic` o el extractor falso según `LLM_PROVIDER`, siempre respondiendo un `AnalisisTecnico`.
