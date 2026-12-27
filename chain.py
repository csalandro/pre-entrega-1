"""
La cadena que analiza un texto técnico: el prompt.
Parte del flujo: texto → prompt → modelo → AnalisisTecnico.
"""

from langchain_core.prompts import ChatPromptTemplate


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
