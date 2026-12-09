"""Crecimiento logístico de biomasa aérea seca y estimación de cosecha."""

from collections.abc import Sequence
from dataclasses import replace
from math import isfinite

from comun.flujos import Flujo
from comun.modelos.logistico import curva_logistica
from subsistemas.produccion.modelo import calcular


def simular_logistico(
    *,
    producto: str,
    territorio: str,
    periodo: str,
    fuente: str,
    area_cosechada_ha: float,
    biomasa_inicial_t_ha: float,
    capacidad_t_ha: float,
    tasa_diaria: float | Sequence[float],
    dias: int,
    indice_cosecha: float,
) -> tuple[list[float], Flujo]:
    """Devuelve biomasa diaria (t/ha) y masa seca del producto cosechado (t)."""
    if not isfinite(indice_cosecha) or not 0 <= indice_cosecha <= 1:
        raise ValueError("El índice de cosecha debe estar entre 0 y 1.")

    # La ecuación compartida se llama desde comun/modelos/logistico.py.
    biomasa = curva_logistica(
        valor_inicial=biomasa_inicial_t_ha,
        capacidad=capacidad_t_ha,
        tasa=tasa_diaria,
        pasos=dias,
    )
    flujo = calcular(
        producto=producto, territorio=territorio, periodo=periodo, fuente=fuente,
        area_cosechada_ha=area_cosechada_ha,
        rendimiento_t_ha=biomasa[-1] * indice_cosecha,
    )
    return biomasa, replace(flujo, metodo="Biomasa logística × índice de cosecha × área")
