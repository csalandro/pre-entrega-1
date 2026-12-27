"""
Formulario AnalisisTecnico: lo que el modelo tiene que completar y lo que valida los datos.
Parte del flujo: texto → prompt → modelo → AnalisisTecnico.
"""

from typing import Literal  # Literal: solo permite esos valores exactos

from pydantic import BaseModel, Field  # BaseModel: el formulario (como una interface de Zod en TS)


class AnalisisTecnico(BaseModel):
    """Resultado del análisis de un texto técnico."""

    # Lista de tecnologías: no puede venir vacía.
    tecnologias: list[str] = Field(min_length=1)

    # Nivel de criticidad: solo acepta "baja", "media" o "alta".
    nivel_de_criticidad: Literal["baja", "media", "alta"]

    # Resumen corto del texto: no puede estar vacío.
    resumen_tecnico: str = Field(min_length=1)
