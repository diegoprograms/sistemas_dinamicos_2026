import unittest

from comun.flujos import TipoFlujo
from subsistemas.produccion.modelo import calcular


class ProduccionTest(unittest.TestCase):
    def setUp(self):
        self.entradas = dict(
            producto="Fríjol seco", territorio="Facatativá", periodo="2026-11",
            area_cosechada_ha=5, rendimiento_t_ha=2.5, fuente="Ejemplo sintético",
        )

    def test_calcula_flujo_de_cosecha(self):
        flujo = calcular(**self.entradas)
        self.assertEqual(flujo.toneladas, 12.5)
        self.assertEqual(flujo.tipo, TipoFlujo.COSECHA)
        self.assertEqual(flujo.periodo, "2026-11")

    def test_rechaza_rendimiento_negativo(self):
        self.entradas["rendimiento_t_ha"] = -1
        with self.assertRaises(ValueError):
            calcular(**self.entradas)
