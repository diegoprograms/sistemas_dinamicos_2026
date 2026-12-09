"""Registro comunitario de movimientos y pérdidas."""

from backend.aportes import atender
from comun.flujos import TipoFlujo

CAMPOS = ("fecha", "producto", "tipo", "cantidad_kg", "fuente")
TIPOS = (TipoFlujo.ENTRADA_EXTERNA.value, TipoFlujo.SALIDA.value, TipoFlujo.PERDIDA.value)


def aportes(servidor, solicitud):
    atender(servidor, solicitud, "intercambio-perdidas", CAMPOS, TIPOS)
