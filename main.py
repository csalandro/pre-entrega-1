"""
Ejemplo para correr el analizador de textos técnicos.
Parte del flujo: texto → prompt → modelo → AnalisisTecnico.
"""

import asyncio

from chain import process_text

# 1) TEXTO DE EJEMPLO: un log de error con tecnologías mencionadas.
TEXTO_EJEMPLO = (
    "ERROR 503 en /api/pedidos: la API en FastAPI no responde en horario pico. "
    "Redis devuelve timeouts y PostgreSQL llegó al máximo de conexiones."
)


# 2) PROGRAMA PRINCIPAL: analiza el texto e imprime el resultado.
async def main():
    """Analiza el texto de ejemplo e imprime el JSON resultante."""
    # Llamamos a la cadena (puede devolver None si algo falla).
    resultado = await process_text(TEXTO_EJEMPLO)

    # Si todo falló, mostramos un aviso y terminamos.
    if resultado is None:
        print("No se pudo analizar el texto.")
        return

    # Si salió bien, mostramos el JSON con los 3 campos.
    print(resultado.model_dump_json(indent=2))


# 3) ARRANQUE: corre main() cuando se ejecuta el archivo (como `node main.js`).
if __name__ == "__main__":
    asyncio.run(main())
