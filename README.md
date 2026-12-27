# Extractor de información técnica

Recibe un texto técnico suelto (un log de error, la descripción de una arquitectura, un mensaje de un compañero) y devuelve la información importante ordenada y validada.

## Qué devuelve

Un `AnalisisTecnico` con estos 3 campos:

| Campo | Tipo | Regla |
|---|---|---|
| `tecnologias` | lista de textos | No puede estar vacía |
| `nivel_de_criticidad` | texto | Solo `baja`, `media` o `alta` |
| `resumen_tecnico` | texto | Una o dos oraciones |

## Requisitos

- Python 3.12 o superior.
- Conexión a Internet para instalar las dependencias.
- Para usar OpenAI o Anthropic: una API key válida de ese proveedor. Con `mock` no hace falta ninguna clave.

Ejecutá los comandos desde la carpeta raíz del proyecto, donde está `main.py`.

## 1. Crear y activar el entorno virtual

En Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación, podés usar directamente `.\.venv\Scripts\python.exe` en lugar de `python` en los siguientes comandos, sin activar el entorno.

En Linux o macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Comprobá que el intérprete sea Python 3.12:

```bash
python --version
```

## 2. Instalar las dependencias

Con el entorno virtual activado:

```bash
python -m pip install -r requirements.txt
```

## 3. Configurar el archivo .env

Copiá la plantilla:

En Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

En Linux o macOS:

```bash
cp .env.example .env
```

Editá `.env` y elegí un proveedor con `LLM_PROVIDER`:

- `mock`: funciona localmente, sin clave ni Internet, y devuelve siempre un resultado de ejemplo. Es el valor que trae `.env.example`.
- `openai`: poné tu clave en `OPENAI_API_KEY` (y si querés cambiá `OPENAI_MODEL`).
- `anthropic`: poné tu clave en `ANTHROPIC_API_KEY` (y si querés cambiá `ANTHROPIC_MODEL`).

Por ejemplo, para OpenAI:

```dotenv
LLM_PROVIDER=openai
OPENAI_API_KEY=tu_api_key_de_openai
OPENAI_MODEL=gpt-6-luna
```

No compartas tus claves ni subas `.env` al repositorio (ya está excluido en `.gitignore`).

## 4. Correr el programa

Con el entorno activado:

```bash
python main.py
```

El programa analiza un log de error de ejemplo e imprime el resultado como JSON. Con `mock` funciona sin Internet; con `openai` o `anthropic` hace una consulta real que puede generar cargos. Si después de los reintentos no puede analizar el texto, muestra un mensaje de error en la consola.

Ejemplo de salida JSON:

```json
{
  "tecnologias": [
    "FastAPI",
    "Redis",
    "PostgreSQL"
  ],
  "nivel_de_criticidad": "alta",
  "resumen_tecnico": "API con caché en Redis y base PostgreSQL; se cae con muchas conexiones."
}
```

## 5. Correr los tests

Con las dependencias instaladas:

```bash
python -m pytest -v
```

Tienen que pasar los 3 tests (`3 passed`). Usan modelos falsos, así que no necesitan API keys ni gastan tokens.

## Cómo funciona

El flujo es `texto → prompt → modelo → AnalisisTecnico`:

- `schemas.py`: define el formulario `AnalisisTecnico` con las validaciones.
- `chain.py`: tiene el `prompt`, elige el modelo según `LLM_PROVIDER`, arma la cadena con hasta 3 reintentos y expone `process_text()`.
- `main.py`: el ejemplo que se puede correr.
- `tests/test_chain.py`: los tests con modelos falsos.

Si el modelo completa mal el formulario, la cadena reintenta hasta 3 veces. Si sigue fallando, o si la API key es inválida o no hay Internet, `process_text()` escribe un error en el log y devuelve `None` sin romper el programa.
