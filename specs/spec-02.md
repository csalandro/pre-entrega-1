# spec-02 · El formulario (`schemas.py`)

**Estado:** IMPLEMENTADO
<!-- PENDIENTE → APROBADO (lo cambia el profesor) → IMPLEMENTADO (lo cambia el agente) -->

**Paso del plan:** 2 · **Archivos que toca:** `schemas.py`

## Qué se hace

Reemplazamos el contenido de `schemas.py` por el formulario `AnalisisTecnico`. Es lo que el modelo tiene que completar y lo que valida que la respuesta tenga el formato pedido. Las clases viejas (`ChatMessage`, `ModelConfig`, `ModelResponse`) se van.

## Nombres que se usan

- `schemas.py` → `AnalisisTecnico` (clase Pydantic)
- Campos: `tecnologias`, `nivel_de_criticidad`, `resumen_tecnico`

## Criterios de aceptación

- [x] `schemas.py` define la clase `AnalisisTecnico` (hereda de `BaseModel`) con estos 3 campos:
  - `tecnologias`: lista de textos (`list[str]`) que no puede estar vacía.
  - `nivel_de_criticidad`: solo acepta `"baja"`, `"media"` o `"alta"`.
  - `resumen_tecnico`: texto (`str`), no vacío. La regla de "una o dos oraciones" se le pide al modelo en el prompt (Paso 3).
- [x] Ya no están las clases viejas `ChatMessage`, `ModelConfig` ni `ModelResponse`.
- [x] Se puede crear un `AnalisisTecnico` válido con el ejemplo de `SPEC.md` (sin errores).
- [x] La verificación del paso: crear uno con `nivel_de_criticidad="urgente"` tiene que dar `ValidationError`.
- [x] También se prueba con `tecnologias=[]` → tiene que dar `ValidationError`.
- [x] El archivo tiene su docstring arriba, la clase su docstring de una línea y un comentario corto arriba de cada campo (`AGENTS.md`).
- [x] No se hace `git commit` ni `git push`.

## Fuera de este paso

- El prompt y la cadena (`chain.py`, Pasos 3, 4 y 5).
- Cambiar `main.py` y los tests (Pasos 6 y 7). Mientras tanto, `main.py` y `tests/test_llm.py` van a fallar porque usan las clases viejas; se reemplazan en esos pasos.
- Tocar cualquier otro archivo.

## Commit sugerido

```bash
git add schemas.py specs/spec-02.md PLAN.md
git commit -m "feat: agregar el formulario AnalisisTecnico (spec-02)"
```

Se reemplaza `schemas.py` por el formulario `AnalisisTecnico` con `tecnologias` (lista no vacía), `nivel_de_criticidad` (`baja`, `media` o `alta`) y `resumen_tecnico` (texto no vacío). Se eliminan las clases viejas de la pre-entrega 1.
