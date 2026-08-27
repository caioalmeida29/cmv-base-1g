"""Integração nos dados fictícios: nenhum prato muda de custo (a garantia central)."""

import os
import unittest

from cmv.loader import carregar_preparos, carregar_usos
from cmv.standardize import custo_por_prato, padronizar

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


class TestInvariancia(unittest.TestCase):
    def setUp(self):
        self.preparos = carregar_preparos(os.path.join(DATA, "preparos.csv"))
        self.usos = carregar_usos(os.path.join(DATA, "usos.csv"))
        self.r = padronizar(self.preparos, self.usos)

    def test_nenhum_prato_muda_de_custo(self):
        antes = custo_por_prato(self.usos)
        depois = custo_por_prato(self.r.usos_saida)
        self.assertEqual(set(antes), set(depois))
        for prato in antes:
            self.assertAlmostEqual(antes[prato], depois[prato], places=2)

    def test_contagem_padronizados_e_revertidos(self):
        self.assertEqual(self.r.padronizados, 2)
        self.assertEqual(self.r.revertidos, 3)


if __name__ == "__main__":
    unittest.main()
