"""Leitura das fichas técnicas (CSV) para o modelo."""

from __future__ import annotations

import csv
import os

from .model import Preparo, Uso


def _num(valor, padrao=0.0) -> float:
    """Converte texto em número. Vazio -> padrão. Aceita vírgula decimal."""
    s = str(valor).strip()
    if s == "":
        return padrao
    return float(s.replace(".", "").replace(",", ".")) if ("," in s) else float(s)


def carregar_preparos(caminho: str) -> dict[str, Preparo]:
    if not os.path.exists(caminho):
        raise FileNotFoundError(f"Arquivo de preparos não encontrado: {caminho}")
    preparos: dict[str, Preparo] = {}
    with open(caminho, newline="", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            nome = (linha.get("preparo") or "").strip()
            if not nome:
                continue
            preparos[nome] = Preparo(
                nome=nome,
                custo_total=_num(linha.get("custo_total")),
                rendimento_valor=_num(linha.get("rendimento_valor")),
                rendimento_unidade=(linha.get("rendimento_unidade") or "").strip(),
            )
    return preparos


def carregar_usos(caminho: str) -> list[Uso]:
    if not os.path.exists(caminho):
        raise FileNotFoundError(f"Arquivo de usos não encontrado: {caminho}")
    usos: list[Uso] = []
    with open(caminho, newline="", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            prato = (linha.get("prato") or "").strip()
            preparo = (linha.get("preparo") or "").strip()
            if not prato or not preparo:
                continue
            usos.append(
                Uso(
                    prato=prato,
                    preparo=preparo,
                    quantidade=_num(linha.get("quantidade")),
                    unidade=(linha.get("unidade") or "").strip(),
                    custo_linha=_num(linha.get("custo_linha")),
                )
            )
    return usos
