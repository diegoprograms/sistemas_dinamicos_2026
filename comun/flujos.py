from dataclasses import dataclass
from enum import Enum
from math import isfinite


class TipoFlujo(str, Enum):
    COSECHA = "cosecha"
    ENTRADA_EXTERNA = "entrada_externa"
    SALIDA = "salida"
    PERDIDA = "perdida"
    CONSUMO = "consumo"


@dataclass(frozen=True)
class Flujo:
    producto: str
    territorio: str
    periodo: str
    tipo: TipoFlujo
    toneladas: float
    fuente: str
    metodo: str

    def __post_init__(self):
        campos = (self.producto, self.territorio, self.periodo,
                  self.fuente, self.metodo)
        if any(not campo.strip() for campo in campos):
            raise ValueError("Los campos de identificación y procedencia son obligatorios.")
        if not isinstance(self.tipo, TipoFlujo):
            raise ValueError("El tipo debe pertenecer a TipoFlujo.")
        if not isfinite(self.toneladas) or self.toneladas < 0:
            raise ValueError("La cantidad debe ser finita y no negativa.")
