"""
La cadena que analiza un texto técnico: prompt, modelo, reintentos y process_text().
Parte del flujo: texto → prompt → modelo → AnalisisTecnico.
"""

import logging  # escribe mensajes en la consola (éxito o error)

from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda  # envuelve una función para usarla en una cadena
from langchain_openai import ChatOpenAI

from config import settings
from schemas import AnalisisTecnico

# 1) PROMPT: arma los mensajes que le mandamos al modelo.
#    {texto} es un hueco que se completa al invocar el prompt (como `${texto}` en JS).
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Sos un analista técnico. Analizá el texto y devolvé: "
            "tecnologias (lista de las tecnologías mencionadas), "
            "nivel_de_criticidad (baja, media o alta) y "
            "resumen_tecnico (una o dos oraciones). Respondé en español.",
        ),
        ("human", "{texto}"),
    ]
)


# 2) EXTRACTOR FALSO: devuelve siempre el mismo resultado, sin gastar tokens.
def extractor_falso(mensajes):
    """Ignora los mensajes y devuelve siempre el mismo AnalisisTecnico (gratis y sin clave)."""
    return AnalisisTecnico(
        tecnologias=["FastAPI", "Redis", "PostgreSQL"],
        nivel_de_criticidad="alta",
        resumen_tecnico="API con caché en Redis y base PostgreSQL; se cae con muchas conexiones.",
    )


# 3) MODELO: elige el proveedor según LLM_PROVIDER del .env.
def crear_extractor():
    """Según LLM_PROVIDER devuelve un modelo que responde un AnalisisTecnico."""
    # mock: usa el extractor falso, sin key ni internet (como un mock en Jest).
    if settings.llm_provider == "mock":
        return RunnableLambda(extractor_falso)

    # openai: cliente de LangChain con la key y el modelo del .env.
    if settings.llm_provider == "openai":
        modelo = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
        )
        return modelo.with_structured_output(AnalisisTecnico)

    # anthropic: cliente de LangChain con la key y el modelo del .env.
    if settings.llm_provider == "anthropic":
        modelo = ChatAnthropic(
            model=settings.anthropic_model,
            api_key=settings.anthropic_api_key,
        )
        return modelo.with_structured_output(AnalisisTecnico)

    # Cualquier otro valor es un error de configuración.
    raise ValueError(f"Proveedor desconocido: {settings.llm_provider}")


# 4) LOGS: mostramos los mensajes desde nivel INFO en la consola.
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# 5) CADENA: une el prompt con el extractor y los reintentos.
def crear_cadena(extractor=None):
    """Arma prompt | extractor con hasta 3 intentos; si no le pasan extractor, usa crear_extractor()."""
    # Si no viene extractor (por ejemplo, en los tests), lo creamos según LLM_PROVIDER.
    if extractor is None:
        extractor = crear_extractor()

    # with_retry: si el modelo falla (por ejemplo, completa mal el formulario), reintenta hasta 3 veces.
    extractor_con_reintentos = extractor.with_retry(stop_after_attempt=3)
    return prompt | extractor_con_reintentos


# 6) FUNCIÓN PRINCIPAL: procesa un texto sin romper el programa si algo falla.
async def process_text(texto, cadena=None):
    """Analiza un texto y devuelve un AnalisisTecnico, o None si falla."""
    # Si no le pasan una cadena (por ejemplo, en los tests), usamos la normal.
    if cadena is None:
        cadena = crear_cadena()

    # try/except: atrapamos cualquier error (API key, sin internet, validación) y devolvemos None.
    try:
        resultado = await cadena.ainvoke({"texto": texto})
        logger.info("Análisis listo: %s", resultado)
        return resultado
    except Exception as error:
        logger.error("No se pudo analizar el texto: %s", error)
        return None
