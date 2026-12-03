import json
from dataclasses import asdict
from math import isfinite
from pathlib import Path
import tomllib

from comun.flujos import Flujo, TipoFlujo


def calcular(
    *,
    producto: str,
    territorio: str,
    periodo: str,
    area_cosechada_ha: float,
    rendimiento_t_ha: float,
    fuente: str,
) -> Flujo:
    entradas = (area_cosechada_ha, rendimiento_t_ha)
    if any(not isfinite(valor) or valor < 0 for valor in entradas):
        raise ValueError("El área cosechada y el rendimiento deben ser finitos y no negativos.")

    return Flujo(
        producto=producto,
        territorio=territorio,
        periodo=periodo,
        tipo=TipoFlujo.COSECHA,
        toneladas=area_cosechada_ha * rendimiento_t_ha,
        fuente=fuente,
        metodo="Área cosechada × rendimiento",
    )


if __name__ == "__main__":
    ruta = Path(__file__).with_name("parametros.toml")
    with ruta.open("rb") as archivo:
        entradas = tomllib.load(archivo)["ejemplo"]
    print(json.dumps(asdict(calcular(**entradas)), ensure_ascii=False, indent=2))
