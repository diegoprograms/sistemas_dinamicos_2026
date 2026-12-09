"""Solución analítica de la ecuación de crecimiento logístico."""

from collections.abc import Sequence
from itertools import accumulate
from math import exp, isfinite


def curva_logistica(
    *,
    valor_inicial: float,
    capacidad: float,
    tasa: float | Sequence[float],
    pasos: int,
) -> list[float]:
    """Evalúa la solución desde 0 hasta pasos, en intervalos unitarios.

    La tasa puede ser un número positivo constante o una secuencia con una
    tasa no negativa por intervalo. La capacidad y el valor inicial deben
    tener las mismas unidades.
    """
    if not all(map(isfinite, (valor_inicial, capacidad))):
        raise ValueError("El valor inicial y la capacidad deben ser finitos.")
    if not 0 < valor_inicial <= capacidad:
        raise ValueError("Se requiere 0 < valor inicial ≤ capacidad.")
    if type(pasos) is not int or pasos < 1:
        raise ValueError("Se requiere un número entero positivo de pasos.")

    if isinstance(tasa, (int, float)):
        if not isfinite(tasa) or tasa <= 0:
            raise ValueError("La tasa constante debe ser finita y positiva.")
        acumulados = (tasa * paso for paso in range(pasos + 1))
    else:
        if not isinstance(tasa, Sequence) or isinstance(tasa, (str, bytes, bytearray)):
            raise ValueError("Usa una tasa constante o una secuencia de tasas por intervalo.")
        if len(tasa) != pasos:
            raise ValueError("Se requiere una tasa por cada intervalo.")
        if any(
            not isinstance(valor, (int, float)) or not isfinite(valor) or valor < 0
            for valor in tasa
        ):
            raise ValueError("Las tasas por intervalo deben ser finitas y no negativas.")
        acumulados = accumulate(tasa, initial=0.0)

    proporcion_inicial = valor_inicial / capacidad
    return [
        valor_inicial / (
            proporcion_inicial + (1 - proporcion_inicial) * exp(-acumulado)
        )
        for acumulado in acumulados
    ]
