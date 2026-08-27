"""Modelo de dados: preparos e seus usos nos pratos."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Preparo:
    """Uma preparação intermediária (ex.: um molho), produzida em lote.

    custo_total: custo para produzir o lote inteiro.
    rendimento_valor / rendimento_unidade: quanto o lote rende (ex.: 3, "kg").
    O custo por grama sai de custo_total / rendimento_em_gramas.
    """

    nome: str
    custo_total: float
    rendimento_valor: float
    rendimento_unidade: str


@dataclass
class Uso:
    """Um uso de um preparo dentro de um prato (uma linha da ficha técnica).

    custo_linha: o custo desta linha como está REGISTRADO hoje na ficha.
    É contra esse valor que a prova de invariância é feita.
    """

    prato: str
    preparo: str
    quantidade: float
    unidade: str
    custo_linha: float
