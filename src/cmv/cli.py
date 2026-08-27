"""
Linha de comando da demonstração.

Uso:
    python -m cmv
    python -m cmv --data ./data

Lê as fichas fictícias (preparos + usos), roda a padronização para base de 1g
com prova de invariância e reversão atômica, e imprime o relatório.
"""

from __future__ import annotations

import argparse
import os
import sys

from .loader import carregar_preparos, carregar_usos
from .report import montar_relatorio
from .standardize import padronizar

AQUI = os.path.dirname(os.path.abspath(__file__))
DATA_PADRAO = os.path.normpath(os.path.join(AQUI, "..", "..", "data"))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Padronização de CMV para base de 1 grama.")
    p.add_argument("--data", default=DATA_PADRAO, help="Pasta com preparos.csv e usos.csv.")
    args = p.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    preparos = carregar_preparos(os.path.join(args.data, "preparos.csv"))
    usos = carregar_usos(os.path.join(args.data, "usos.csv"))

    resultado = padronizar(preparos, usos)
    print(montar_relatorio(resultado, usos))
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
