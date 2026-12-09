"""Crecimiento logístico de biomasa aérea seca y estimación de cosecha."""

from dataclasses import replace
from math import exp, isfinite

from comun.flujos import Flujo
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
    tasa_diaria: float,
    dias: int,
    indice_cosecha: float,
) -> tuple[list[float], Flujo]:
    """Devuelve biomasa diaria (t/ha) y masa de grano en la cosecha (t)."""
    valores = biomasa_inicial_t_ha, capacidad_t_ha, tasa_diaria, indice_cosecha
    if not all(map(isfinite, valores)):
        raise ValueError("Los parámetros logísticos deben ser finitos.")
    if not 0 < biomasa_inicial_t_ha <= capacidad_t_ha or tasa_diaria <= 0:
        raise ValueError("Se requiere 0 < biomasa inicial ≤ capacidad y tasa > 0.")
    if type(dias) is not int or dias < 1 or not 0 <= indice_cosecha <= 1:
        raise ValueError("Se requieren días enteros positivos e índice de cosecha entre 0 y 1.")

    proporcion_inicial = biomasa_inicial_t_ha / capacidad_t_ha
    biomasa = [
        biomasa_inicial_t_ha / (
            proporcion_inicial + (1 - proporcion_inicial) * exp(-tasa_diaria * dia)
        )
        for dia in range(dias + 1)
    ]
    flujo = calcular(
        producto=producto, territorio=territorio, periodo=periodo, fuente=fuente,
        area_cosechada_ha=area_cosechada_ha,
        rendimiento_t_ha=biomasa[-1] * indice_cosecha,
    )
    return biomasa, replace(flujo, metodo="Biomasa logística × índice de cosecha × área")
