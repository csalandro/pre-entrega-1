# spec-08 · El README

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambia el profesor) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 8 · **Archivos que toca:** `README.md`

## Qué se hace

Reemplazamos el `README.md` de la pre-entrega 1 por uno que explique este proyecto: qué hace, cómo instalarlo y correrlo, cómo probarlo y un ejemplo de salida JSON. La idea es que otra persona pueda seguirlo desde cero en una carpeta nueva.

## Nombres que se usan

- `README.md` (reemplaza el contenido)
- Comandos que tienen que coincidir con el proyecto: `pip install -r requirements.txt`, `python main.py`, `python -m pytest -v`
- Variables del `.env.example`: `LLM_PROVIDER` (`mock`, `openai` o `anthropic`) y las API keys

## Criterios de aceptación

- [x] El `README.md` explica qué hace el programa: recibe un texto técnico y devuelve un `AnalisisTecnico` con `tecnologias`, `nivel_de_criticidad` y `resumen_tecnico`.
- [x] Explica cómo instalarlo paso a paso: crear/activar el entorno virtual (`.venv`), instalar con `pip install -r requirements.txt`, copiar `.env.example` a `.env` y elegir `LLM_PROVIDER` (`mock` no necesita clave; `openai` y `anthropic` sí).
- [x] Explica cómo correrlo (`python main.py`) y cómo correr los tests (`python -m pytest -v`).
- [x] Incluye un ejemplo de salida JSON con los 3 campos.
- [x] La verificación del paso: copiar el proyecto a una carpeta nueva (sin `.venv` ni `.env`), seguir el README al pie de la letra y comprobar que `python main.py` muestra el JSON y que `python -m pytest -v` da `3 passed`.
- [x] No se toca ningún archivo de código (`chain.py`, `schemas.py`, `main.py`, `config.py`, tests) ni se hace `git commit` o `git push`.

## Fuera de este paso

- Cambiar código, tests o configuración.
- Documentar cosas que el proyecto no tiene (base de datos, API web, análisis de archivos).

## Commit sugerido

```bash
git add README.md specs/spec-08.md PLAN.md
git commit -m "docs: actualizar README con instalacion, uso y ejemplo JSON (spec-08)"
```

Se reemplaza el `README.md` de la pre-entrega 1 por la documentación del extractor: qué devuelve, instalación con `.venv` y `.env`, cómo correr `main.py` y los tests, y un ejemplo de salida JSON.
