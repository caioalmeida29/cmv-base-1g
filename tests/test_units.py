"""Conversão de unidades: peso converte; não-peso levanta erro (não adivinha)."""

import unittest

from cmv.units import UnidadeNaoConversivel, para_gramas


class TestUnits(unittest.TestCase):
    def test_converte_peso(self):
        self.assertEqual(para_gramas(1, "kg"), 1000.0)
        self.assertEqual(para_gramas(0.2, "kg"), 200.0)
        self.assertEqual(para_gramas(150, "g"), 150.0)

    def test_unidade_nao_peso_levanta(self):
        with self.assertRaises(UnidadeNaoConversivel):
            para_gramas(1, "un")
        with self.assertRaises(UnidadeNaoConversivel):
            para_gramas(1, "")


if __name__ == "__main__":
    unittest.main()
