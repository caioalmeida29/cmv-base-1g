"""
Conversão de unidades de peso para gramas.

A padronização "base 1 grama" só faz sentido para insumos/preparos medidos em
peso. Unidades fora disso (ex.: "un", "porção") NÃO são convertíveis e devem
ser sinalizadas em vez de "adivinhadas", parte do desenho fail-safe.
"""

from __future__ import annotations


class UnidadeNaoConversivel(Exception):
    """Levantada quando a unidade não pode ser convertida para peso (gramas)."""


# Fatores para gramas. Deliberadamente restrito a peso.
FATORES_G = {
    "kg": 1000.0,
    "quilo": 1000.0,
    "quilos": 1000.0,
    "g": 1.0,
    "gr": 1.0,
    "grama": 1.0,
    "gramas": 1.0,
}


def para_gramas(valor: float, unidade: str) -> float:
    u = str(unidade).strip().lower()
    if u not in FATORES_G:
        raise UnidadeNaoConversivel(f"unidade não conversível para peso: {unidade!r}")
    return valor * FATORES_G[u]
