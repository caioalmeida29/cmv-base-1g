"""Relatório de padronização + prova de invariância de custo por prato."""

from __future__ import annotations

from .model import Uso
from .standardize import Resultado, custo_por_prato


def _moeda(v: float) -> str:
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def montar_relatorio(resultado: Resultado, usos_originais: list[Uso]) -> str:
    L = []
    total = len(resultado.preparos)
    L.append("=" * 68)
    L.append("  Padronização de CMV para base de 1 grama")
    L.append("=" * 68)
    L.append("")
    L.append(
        f"Preparos: {total}  |  padronizados: {resultado.padronizados}"
        f"  |  revertidos: {resultado.revertidos}"
    )

    padronizados = [r for r in resultado.preparos.values() if r.status == "padronizado"]
    revertidos = [r for r in resultado.preparos.values() if r.status == "revertido"]

    if padronizados:
        L.append("")
        L.append("Padronizados (base 1g; custo de cada prato preservado):")
        for r in padronizados:
            por_g = f"{r.custo_por_grama:.6f}".replace(".", ",")
            L.append(f"  • {r.nome:<22} R$ {por_g}/g")

    if revertidos:
        L.append("")
        L.append("Revertidos para revisão manual (fail-safe; nada foi alterado):")
        for r in revertidos:
            L.append(f"  • {r.nome:<22} {r.motivo}")

    # Prova de invariância: custo por prato antes x depois.
    antes = custo_por_prato(usos_originais)
    depois = custo_por_prato(resultado.usos_saida)
    revertidos_nomes = {r.nome for r in revertidos}
    pratos_afetados = _pratos_com_preparo(usos_originais, revertidos_nomes)

    L.append("")
    L.append("Invariância de custo por prato (antes × depois):")
    L.append(f"  {'prato':<16}{'antes':>13}{'depois':>13}{'Δ':>10}  status")
    mudou = 0
    for prato in sorted(antes):
        a = antes[prato]
        d = depois.get(prato, 0.0)
        delta = round(d - a, 2)
        if abs(delta) > 0.001:
            mudou += 1
        nota = "contém preparo revertido" if prato in pratos_afetados else "ok"
        L.append(
            f"  {prato:<16}{_moeda(a):>13}{_moeda(d):>13}{_moeda(delta):>10}  {nota}"
        )
    L.append("")
    L.append(f"  → {mudou} prato(s) tiveram o custo total alterado.")
    return "\n".join(L)


def _pratos_com_preparo(usos: list[Uso], nomes: set) -> set:
    return {u.prato for u in usos if u.preparo in nomes}
