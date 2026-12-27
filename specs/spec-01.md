# spec-01 · Preparar la carpeta (a partir de la pre-entrega 1)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambia el profesor) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 1 · **Archivos que toca:** `requirements.txt`, `.gitignore`, y borra archivos de la pre-entrega 1

## Qué se hace

Dejamos lista la carpeta para empezar la pre-entrega 2. Sacamos los archivos viejos que LangChain ya reemplaza, agregamos las librerías nuevas a `requirements.txt` y sumamos `.pytest_cache/` al `.gitignore`. No se escribe código nuevo en este paso.

## Nombres que se usan

- `config.py` → `settings` (se queda igual; se usa en la verificación)
- `LLM_PROVIDER` (variable del `.env` que lee `config.py`)

## Criterios de aceptación

- [x] Se borran los archivos viejos que LangChain reemplaza: `base.py`, `anthropic_client.py`, `openai_client.py`, `mock_client.py` y `llm_fabric.py` (son los `cliente_*.py` y `fabrica.py` de la pre-entrega 1).
- [x] No hay carpeta `versiones/` ni archivos `fabrica_v1_*.py` (si no existían, no se hace nada).
- [x] `.venv/` se deja como está: ya fue creado en esta carpeta (su `pyvenv.cfg` apunta a esta ruta).
- [x] `config.py` conserva su contenido y suma al final `settings = Settings()` (aprobado para que funcione la verificación); `.env`, `.env.example`, `schemas.py` y `main.py` se quedan igual por ahora.
- [x] `requirements.txt` incluye `langchain-openai`, `langchain-anthropic` y `pytest`, y se instalan con `pip install -r requirements.txt`.
- [x] `.gitignore` incluye la línea `.pytest_cache/`.
- [x] La verificación del paso: `python -c "from config import settings; print(settings.llm_provider)"` → muestra `mock` (o el proveedor que tenga el `.env`).
- [x] No se hace `git commit` ni `git push`.

## Fuera de este paso

- Cambiar `schemas.py` (Paso 2), crear `chain.py` (Pasos 3, 4 y 5), cambiar `main.py` (Paso 6).
- Crear `tests/test_chain.py`, `tests/__init__.py` y `pytest.ini` (Paso 7). Ojo: `tests/test_llm.py` prueba los archivos que se borran; se reemplaza en ese paso.
- Actualizar `README.md` (Paso 8).

## Commit sugerido

```bash
git add .gitignore requirements.txt config.py base.py anthropic_client.py openai_client.py mock_client.py llm_fabric.py specs/spec-01.md PLAN.md
git commit -m "chore: preparar carpeta para la pre-entrega 2 (spec-01)"
```

Se borran los clientes, la fábrica y los reintentos escritos a mano (LangChain ya los trae), se agregan `langchain-openai`, `langchain-anthropic` y `pytest`, y se suma `.pytest_cache/` al `.gitignore`. `config.py` suma la instancia `settings = Settings()` para poder importarla.
