# spec-03 · El prompt (`chain.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambia el profesor) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 3 · **Archivos que toca:** `chain.py` (archivo nuevo)

## Qué se hace

Creamos `chain.py` con el `prompt`: la plantilla de mensajes que se le manda al modelo. Tiene un mensaje *system* con las instrucciones (qué analizar y cómo completar el formulario) y uno *human* con el hueco `{texto}` donde entra el texto del usuario. Todavía no llama a ningún modelo.

## Nombres que se usan

- `chain.py` → `prompt` (plantilla de mensajes: recibe `{"texto": "..."}` → devuelve mensajes para el modelo)

## Criterios de aceptación

- [x] `chain.py` define `prompt` usando `ChatPromptTemplate` (de `langchain_core.prompts`) con 2 mensajes:
  - uno *system*: le dice al modelo que es un analista técnico, que devuelva los 3 campos de `AnalisisTecnico` y las reglas (tecnologías encontradas, criticidad `baja`/`media`/`alta`, resumen de una o dos oraciones, en español).
  - uno *human*: el texto a analizar con el hueco `{texto}`.
- [x] `{texto}` es la única variable de entrada del prompt (se pasa como `{"texto": "..."}`, como `${texto}` en JS).
- [x] La verificación del paso: `python -c "from chain import prompt; print(prompt.invoke({'texto': 'Redis no responde'}).to_string())"` → muestra los 2 mensajes y en el humano aparece `Redis no responde`.
- [x] El archivo tiene su docstring arriba (qué tiene y en qué parte del flujo está), un comentario `# 1) PROMPT` y comentarios cortos que expliquen el prompt (`AGENTS.md`).
- [x] No se hace `git commit` ni `git push`.

## Fuera de este paso

- El modelo, el extractor falso, la cadena y `process_text()` (Pasos 4 y 5).
- Importar claves o crear clientes (no se usa ninguna API en este paso).
- Tocar `schemas.py`, `main.py`, `config.py` o los tests.

## Commit sugerido

```bash
git add chain.py specs/spec-03.md PLAN.md
git commit -m "feat: agregar el prompt de analisis tecnico (spec-03)"
```

Se crea `chain.py` con `prompt`: un mensaje *system* con las instrucciones para completar `AnalisisTecnico` y un mensaje *human* con el hueco `{texto}`.
