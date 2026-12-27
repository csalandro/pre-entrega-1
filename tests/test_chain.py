"""
Tests de la cadena con modelos falsos: nunca piden API key ni gastan tokens.
Parte del flujo: texto → prompt → modelo → AnalisisTecnico.
"""

import asyncio

from langchain_core.runnables import RunnableLambda  # envuelve una función para usarla como modelo falso

from chain import crear_cadena, process_text
from schemas import AnalisisTecnico

# Resultado de ejemplo que devuelven los extractores falsos.
ANALISIS_FALSO = AnalisisTecnico(
    tecnologias=["Redis"],
    nivel_de_criticidad="media",
    resumen_tecnico="Redis no responde.",
)


# Caso 1: con el modelo falso, devuelve un AnalisisTecnico con al menos una tecnología.
def test_devuelve_un_analisis_valido():
    """Devuelve un AnalisisTecnico válido usando un extractor falso."""
    cadena = crear_cadena(RunnableLambda(lambda mensajes: ANALISIS_FALSO))
    resultado = asyncio.run(process_text("Redis no responde", cadena))
    assert isinstance(resultado, AnalisisTecnico)  # es el formulario esperado
    assert len(resultado.tecnologias) >= 1  # trae al menos una tecnología


# Caso 2: si el modelo responde mal la primera vez y bien la segunda, reintenta y devuelve el resultado.
def test_reintenta_si_el_formulario_viene_mal():
    """Reintenta cuando el extractor falso falla una vez y después responde bien."""
    intentos = {"cantidad": 0}  # contador para saber cuántas veces se llamó

    # Extractor falso: falla la primera vez y después devuelve el análisis.
    def falla_una_vez(mensajes):
        intentos["cantidad"] += 1
        if intentos["cantidad"] == 1:
            raise ValueError("formulario mal completado")
        return ANALISIS_FALSO

    cadena = crear_cadena(RunnableLambda(falla_una_vez))
    resultado = asyncio.run(process_text("Redis no responde", cadena))
    assert resultado == ANALISIS_FALSO  # devuelve el resultado bueno
    assert intentos["cantidad"] == 2  # hizo falta reintentar una vez


# Caso 3: si el modelo responde siempre mal, devuelve None sin romper el programa.
def test_si_siempre_falla_devuelve_none():
    """Devuelve None cuando el extractor falso falla en todos los intentos."""

    # Extractor falso que siempre falla.
    def falla_siempre(mensajes):
        raise ValueError("formulario mal completado")

    cadena = crear_cadena(RunnableLambda(falla_siempre))
    resultado = asyncio.run(process_text("Redis no responde", cadena))
    assert resultado is None  # no rompe el programa: devuelve None
