"""Núcleo: padroniza preservando custo; reverte atômico nos padrões A/B/C; idempotente."""

import unittest

from cmv.model import Preparo, Uso
from cmv.standardize import padronizar


def prep(nome, custo, rend, uni):
    return Preparo(nome, custo, rend, uni)


def uso(prato, preparo, q, u, c):
    return Uso(prato, preparo, q, u, c)


def _chave(usos):
    return sorted(
        (u.prato, u.preparo, u.unidade, round(u.quantidade, 3), round(u.custo_linha, 2))
        for u in usos
    )


class TestPadronizar(unittest.TestCase):
    def test_preparo_limpo_padroniza_e_preserva_custo(self):
        preparos = {"Molho": prep("Molho", 30.0, 3, "kg")}  # custo/g = 0,01
        usos = [uso("P1", "Molho", 150, "g", 1.50), uso("P2", "Molho", 0.2, "kg", 2.00)]
        r = padronizar(preparos, usos)

        self.assertEqual((r.padronizados, r.revertidos), (1, 0))
        self.assertAlmostEqual(r.resultado_de("Molho").custo_por_grama, 0.01, places=6)
        saida = {u.prato: u for u in r.usos_saida}
        self.assertEqual(saida["P2"].unidade, "g")             # kg convertido p/ g
        self.assertAlmostEqual(saida["P2"].quantidade, 200.0, places=3)
        self.assertAlmostEqual(saida["P1"].custo_linha, 1.50, places=2)  # custo intacto

    def test_padrao_A_prova_falha_reverte_atomico(self):
        # 1 uso passaria, o outro quebra a prova (100x). A reversão é ATÔMICA:
        # nem o uso que passaria é convertido.
        preparos = {"Reducao": prep("Reducao", 80.0, 1, "kg")}  # custo/g = 0,08
        usos = [
            uso("Bom", "Reducao", 0.05, "kg", 4.00),      # 50 g -> 0,08*50 = 4,00 (passaria)
            uso("Ruim", "Reducao", 50, "g", 4000.00),      # 0,08*50 = 4,00 vs 4000 -> falha
        ]
        r = padronizar(preparos, usos)

        self.assertEqual(r.revertidos, 1)
        self.assertIn("padrão A", r.resultado_de("Reducao").motivo)
        bom = next(u for u in r.usos_saida if u.prato == "Bom")
        self.assertEqual(bom.unidade, "kg")               # NÃO convertido (atômico)
        self.assertAlmostEqual(bom.quantidade, 0.05, places=3)

    def test_padrao_B_rendimento_sem_unidade_reverte(self):
        preparos = {"Pure": prep("Pure", 15.0, 1, "")}    # rendimento sem unidade
        usos = [uso("Escondidinho", "Pure", 200, "g", 3.00)]
        r = padronizar(preparos, usos)
        self.assertEqual(r.revertidos, 1)
        self.assertIn("padrão B", r.resultado_de("Pure").motivo)

    def test_padrao_C_quantidade_ausente_reverte(self):
        preparos = {"Farofa": prep("Farofa", 10.0, 1, "kg")}
        usos = [uso("Feijoada", "Farofa", 0, "g", 0.00)]
        r = padronizar(preparos, usos)
        self.assertEqual(r.revertidos, 1)
        self.assertIn("padrão C", r.resultado_de("Farofa").motivo)

    def test_idempotencia(self):
        preparos = {"Molho": prep("Molho", 30.0, 3, "kg")}
        usos = [uso("P1", "Molho", 150, "g", 1.50), uso("P2", "Molho", 0.2, "kg", 2.00)]
        r1 = padronizar(preparos, usos)
        r2 = padronizar(preparos, r1.usos_saida)  # rodar de novo sobre a saída
        self.assertEqual(_chave(r1.usos_saida), _chave(r2.usos_saida))
        self.assertEqual(r2.padronizados, r1.padronizados)


if __name__ == "__main__":
    unittest.main()
