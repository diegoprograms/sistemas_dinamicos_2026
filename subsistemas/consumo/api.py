"""Registro de consumo comunitario."""

from backend.aportes import atender

CAMPOS = ("fecha", "producto", "cantidad_kg", "fuente")


def aportes(servidor, solicitud):
    atender(servidor, solicitud, "consumo", CAMPOS, ())
