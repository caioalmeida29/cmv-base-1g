"""
Núcleo: padronizar cada preparo para base de 1 grama, PROVANDO que o custo
de cada uso continua igual, e REVERTENDO o preparo inteiro se a prova falhar.

Ideia central (matemática):
    custo_por_grama = custo_total_do_lote / rendimento_em_gramas
    custo_do_uso    = custo_por_grama * quantidade_em_gramas
Se os dados estão consistentes, esse custo recalculado reproduz o custo que já
está registrado na ficha. Se NÃO reproduz (dentro de R$ 0,01), há algo errado
na linha, e o desenho é fail-safe: em vez de "consertar" e arriscar mudar o
custo do prato, o preparo inteiro é REVERTIDO e sinalizado para revisão manual.

Por que reverter o preparo INTEIRO (atômico): meia padronização deixa a ficha
num estado inconsistente (alguns usos em base 1g, outros não). Ou o preparo
passa em todos os usos, ou fica exatamente como estava.

Idempotência: rodar de novo sobre a saída não muda nada, um preparo já em
base 1g (unidade "g", custo preservado) passa na prova trivialmente.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .model import Preparo, Uso
from .units import UnidadeNaoConversivel, para_gramas

TOLERANCIA = 0.01  # R$, folga para arredondamento; acima disso, reverte.


def _brl(v: float) -> str:
    """Formata em padrão brasileiro (1.234,56) para mensagens de diagnóstico."""
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


@dataclass
class ResultadoPreparo:
    nome: str
    status: str                     # "padronizado" | "revertido"
    motivo: str = ""
    custo_por_grama: float | None = None


@dataclass
class Resultado:
    preparos: dict            # nome -> ResultadoPreparo
    usos_saida: list          # list[Uso] final (padronizado onde passou; original onde reverteu)
    padronizados: int = 0
    revertidos: int = 0

    def resultado_de(self, nome: str) -> ResultadoPreparo:
        return self.preparos[nome]


def _agrupar_por_preparo(usos: list[Uso]) -> dict[str, list[Uso]]:
    grupos: dict[str, list[Uso]] = {}
    for u in usos:
        grupos.setdefault(u.preparo, []).append(u)
    return grupos


def padronizar(
    preparos: dict[str, Preparo],
    usos: list[Uso],
    tolerancia: float = TOLERANCIA,
) -> Resultado:
    grupos = _agrupar_por_preparo(usos)
    resultados: dict[str, ResultadoPreparo] = {}
    usos_saida: list[Uso] = []

    for nome, prep in preparos.items():
        grupo = grupos.get(nome, [])

        # 1) custo por grama a partir do rendimento do lote.
        try:
            rend_g = para_gramas(prep.rendimento_valor, prep.rendimento_unidade)
        except UnidadeNaoConversivel:
            resultados[nome] = ResultadoPreparo(
                nome, "revertido",
                "padrão B: rendimento sem unidade de peso conversível",
            )
            usos_saida.extend(grupo)  # intocado
            continue
        if rend_g <= 0:
            resultados[nome] = ResultadoPreparo(
                nome, "revertido", "padrão B: rendimento zero ou inválido",
            )
            usos_saida.extend(grupo)
            continue
        cpg = prep.custo_total / rend_g

        # 2) prova por uso; qualquer falha reverte o preparo inteiro.
        novos: list[Uso] = []
        falha: str | None = None
        for u in grupo:
            try:
                q_g = para_gramas(u.quantidade, u.unidade)
            except UnidadeNaoConversivel:
                falha = f"padrão C: uso em unidade não conversível para peso [prato {u.prato}]"
                break
            if q_g <= 0:
                falha = f"padrão C: quantidade ausente ou zero [prato {u.prato}]"
                break
            custo_provado = cpg * q_g
            if abs(custo_provado - u.custo_linha) > tolerancia:
                falha = (
                    f"padrão A: prova falhou, base 1g daria R$ {_brl(custo_provado)} "
                    f"vs registrado R$ {_brl(u.custo_linha)} [prato {u.prato}]"
                )
                break
            # custo_linha PRESERVADO de propósito: padroniza a base, não o custo.
            novos.append(
                Uso(
                    prato=u.prato,
                    preparo=nome,
                    quantidade=round(q_g, 3),
                    unidade="g",
                    custo_linha=u.custo_linha,
                )
            )

        if falha is not None:
            # reversão atômica: descarta 'novos', mantém os originais.
            resultados[nome] = ResultadoPreparo(nome, "revertido", falha)
            usos_saida.extend(grupo)
        else:
            resultados[nome] = ResultadoPreparo(
                nome, "padronizado", "", custo_por_grama=cpg,
            )
            usos_saida.extend(novos)

    # Usos órfãos (preparo não cadastrado): mantidos intocados, sem alterar custo.
    for nome, grupo in grupos.items():
        if nome not in preparos:
            usos_saida.extend(grupo)

    padronizados = sum(1 for r in resultados.values() if r.status == "padronizado")
    revertidos = sum(1 for r in resultados.values() if r.status == "revertido")
    return Resultado(resultados, usos_saida, padronizados, revertidos)


def custo_por_prato(usos: list[Uso]) -> dict[str, float]:
    """Soma o custo registrado por prato, usado para provar invariância."""
    totais: dict[str, float] = {}
    for u in usos:
        totais[u.prato] = round(totais.get(u.prato, 0.0) + u.custo_linha, 2)
    return totais
