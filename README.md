# Pre-entrega 1

Ejemplo en Python que consulta un modelo de lenguaje con OpenAI o Anthropic y muestra la respuesta completa y en streaming.

## Requisitos

- Python 3.12 instalado.
- Para proveedores reales: una API key y acceso al modelo configurado.
- Conexión a Internet para instalar dependencias y consultar la API.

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

Comprobá que el intérprete del entorno sea Python 3.12:

```bash
python --version
```

## 2. Instalar las dependencias

Con el entorno virtual activado:

```bash
python -m pip install -r requirements.txt
```

## 3. Configurar el archivo .env

Copiá la plantilla, si todavía no tenés un `.env`.

En Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

En Linux o macOS:

```bash
cp .env.example .env
```

Editá `.env` y elegí una de estas configuraciones. Reemplazá los valores de ejemplo por tu API key y el identificador de un modelo disponible en tu cuenta y compatible con el cliente del proyecto.

Para OpenAI:

```dotenv
LLM_PROVIDER=openai
OPENAI_API_KEY=tu_api_key_de_openai
OPENAI_MODEL=identificador_del_modelo
```

Para Anthropic:

```dotenv
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=tu_api_key_de_anthropic
ANTHROPIC_MODEL=identificador_del_modelo
```

Sin `.env`, se usa `mock`: funciona localmente sin claves ni API. Tambien podes elegirlo con `LLM_PROVIDER=mock`. Para usar `openai` o `anthropic`, configura su clave y un modelo disponible en tu cuenta.

La aplicación carga `.env` automáticamente desde el directorio de ejecución. No compartas tus claves ni subas `.env` al repositorio; ya está excluido mediante `.gitignore`.

## 4. Ejecutar el programa

Desde la raíz del proyecto y con el entorno activado:

```bash
python main.py
```

El programa pregunta por la entropia y muestra una respuesta completa y otra en streaming. Con `mock` todo es local. Con OpenAI o Anthropic realiza dos consultas que pueden generar cargos.

Si aparece `Proveedor LLM desconocido`, revisá `LLM_PROVIDER`. Si falta una API key o el proveedor rechaza la solicitud, revisá la clave, el identificador del modelo y los permisos de tu cuenta.

Para salir del entorno virtual al terminar:

```bash
deactivate
```

## Reintentos y timeout

`AsyncLLMManager` expone `generate()` y `stream()`, con parametros `ModelConfig`. Cada instancia lee `LLM_PROVIDER` al crearse: al cambiarlo, crea un nuevo manager o reinicia el programa.

Ambos modos comparten hasta 3 intentos, timeout de 30 segundos por intento y esperas de 2 y 4 segundos ante errores de conexion, limites de solicitudes o timeout. Los errores permanentes se propagan sin reintentos. Los reintentos internos de los SDKs estan desactivados.

En streaming el timeout abarca todo el intento. Si falla despues de mostrar fragmentos, el reintento inicia una nueva respuesta y puede repetir texto ya mostrado. Una advertencia informa el reinicio; no se garantiza continuidad entre respuestas de distintos intentos.

## Ejecutar los tests

Desde la raiz del proyecto, con las dependencias instaladas y el entorno virtual activado, ejecuta toda la suite:

```bash
python -m unittest discover -s tests -v
```

En Windows (PowerShell), tambien podes ejecutarla sin activar el entorno:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Para ejecutar un solo test, por ejemplo el del proveedor mock:

```bash
python -m unittest discover -s tests -v -k test_mock_without_env_or_credentials
```

Las pruebas usan `unittest` (incluido en Python) y mocks de ambos SDKs. No necesitan un archivo `.env`, claves reales ni llamadas a las APIs. Cubren generacion, streaming, seleccion de proveedor, reintentos y timeout.

Si todas pasan, la salida termina en `OK`. Las advertencias de errores temporales son esperadas en las pruebas de reintentos.
