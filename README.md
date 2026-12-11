# Padronização de fichas de custo (CMV) para base de 1 grama

[![testes](https://github.com/caioalmeida29/cmv-base-1g/actions/workflows/testes.yml/badge.svg)](https://github.com/caioalmeida29/cmv-base-1g/actions/workflows/testes.yml)

Automação que padroniza as fichas técnicas de custo de um cardápio para uma
base única de 1 grama, sem alterar o custo de nenhum prato, e que separa
sozinha o que pode ser convertido com segurança do que precisa de revisão
humana. Reconstrução demonstrativa de uma rotina real de operações, com dados
fictícios.

## O problema

Numa cozinha profissional, o custo de um prato vem de "preparos" (molhos,
bases, massas) produzidos em lote e usados em vários pratos. Nas fichas, esses
preparos estavam registrados em bases diferentes: uns por quilo, outros por
porção, alguns com fórmulas desalinhadas. Resultado: custos que não podiam ser
comparados entre si e uma base de CMV pouco confiável para decidir preço e
margem.

A meta era colocar tudo numa régua única (custo por grama), com uma condição
inegociável: **o custo total de cada prato não pode mudar**. A padronização
arruma a unidade, nunca o custo.

## Por que não dava para simplesmente alterar tudo em massa

Porque as linhas erradas não eram todas erradas do mesmo jeito. No trabalho
real apareceram três tipos diferentes de inconsistência: fórmula com a base
trocada, rendimento sem unidade de peso e uso sem quantidade preenchida.

Uma alteração em massa "cega" converteria as linhas boas e corromperia as
ruins, mudando silenciosamente o custo de pratos. E depois de misturado, não
há como saber qual custo era o certo. Em dado de custo, um erro silencioso é
pior que o problema original.

## Como a solução funciona

1. Para cada preparo, calcula o custo por grama a partir do lote
   (custo total dividido pelo rendimento em gramas).
2. Reexpressa cada uso do preparo nos pratos na base de 1 grama.
3. **Confere, linha a linha, que o custo recalculado reproduz o custo já
   registrado na ficha** (tolerância de R$ 0,01 para arredondamento).
4. Aplica somente o que passou na conferência. O que falhou volta exatamente
   ao estado original e entra na lista de revisão manual, com o motivo.

Rodar de novo sobre o resultado não muda nada, o que torna o processo seguro
de repetir. No trabalho real, a rotina era executada sempre numa cópia da
planilha, nunca no arquivo original.

## A regra de segurança: custo antes ≈ custo depois

```
custo_por_grama = custo_total_do_lote / rendimento_em_gramas
custo_do_uso    = custo_por_grama × quantidade_em_gramas
```

Se a ficha está consistente, esse custo recalculado reproduz o que já estava
registrado, porque trocar a unidade não muda o valor. Quando não reproduz, há
algo errado naquela linha, e o programa não tem como saber qual dos dois
valores é o certo. Então ele não escolhe: preserva o original e sinaliza.

## O que acontece quando a validação falha

O preparo inteiro volta ao estado original, nunca fica meio convertido, e o
motivo é registrado no relatório para revisão humana:

- **Padrão A, a conferência falha:** o custo registrado não bate com o
  recalculado (ex.: uma fórmula montada na base errada, gerando diferença de
  1000 vezes).
- **Padrão B, rendimento sem unidade de peso:** sem saber quantos gramas o
  lote rende, não existe custo por grama.
- **Padrão C, uso sem quantidade:** não há como reexpressar o que não está
  preenchido.

No trabalho real, dezenas de preparos ficaram deliberadamente na lista de
revisão em vez de serem forçados: decidir esses casos era tarefa de gente, não
do script.

## Antes e depois (exemplo da demonstração)

| Preparo | Uso no prato | Como estava | Na base de 1 grama | Resultado |
|---|---|---|---|---|
| Molho de tomate (lote de R$ 30,00 rende 3 kg) | Lasanha | 0,2 kg, custo R$ 2,00 | 200 g, custo R$ 2,00 | **Aprovado.** Custo idêntico, linha convertida. |
| Redução de vinho (lote de R$ 80,00 rende 1 kg) | Filé | 50 g, custo registrado R$ 4.000,00 | 50 g custariam R$ 4,00 | **Bloqueado.** Diferença de 1000x indica erro na ficha; nada é alterado e o preparo vai para revisão. |

## Como experimentar (1 comando, sem dependências)

Requer apenas Python 3.10+.

```bash
PYTHONPATH=src python -m cmv
```

```
Preparos: 5  |  padronizados: 2  |  revertidos: 3

Padronizados (base 1g; custo de cada prato preservado):
  • Molho de tomate        R$ 0,010000/g
  • Molho branco           R$ 0,012000/g

Revertidos para revisão manual (fail-safe; nada foi alterado):
  • Redução de vinho       padrão A: prova falhou, base 1g daria R$ 4,00 vs registrado R$ 4.000,00 [prato Filé]
  • Purê de batata         padrão B: rendimento sem unidade de peso conversível
  • Farofa                 padrão C: quantidade ausente ou zero [prato Feijoada]

Invariância de custo por prato (antes × depois):
  prato                   antes       depois         Δ  status
  Escondidinho          R$ 3,00      R$ 3,00   R$ 0,00  contém preparo revertido
  Espaguete             R$ 1,50      R$ 1,50   R$ 0,00  ok
  Feijoada              R$ 0,00      R$ 0,00   R$ 0,00  contém preparo revertido
  Filé              R$ 4.000,00  R$ 4.000,00   R$ 0,00  contém preparo revertido
  Lasanha               R$ 3,20      R$ 3,20   R$ 0,00  ok

  → 0 prato(s) tiveram o custo total alterado.
```

A última linha é a garantia central: nenhum prato mudou de custo.

No Windows PowerShell, use `$env:PYTHONPATH="src"` antes do comando.

## Testes e detalhes técnicos

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

- Preparo consistente é convertido e o custo de cada uso permanece igual
  (kg vira g, custo intacto).
- Padrão A falha na conferência e o preparo é revertido por inteiro: nem o uso
  que passaria é convertido, para a ficha nunca ficar meio padronizada.
- Padrões B e C são revertidos com o motivo correto.
- Rodar de novo sobre a saída não altera nada.
- Nos dados fictícios, zero pratos mudam de custo.

Unidade que não é peso gera erro explícito em vez de uma conversão adivinhada.
O detalhamento das regras está em [`docs/method.md`](docs/method.md).

## Estrutura

```
cmv-base-1g/
├─ README.md, requirements.txt
├─ data/
│  ├─ preparos.csv                 ← preparos: custo do lote + rendimento
│  └─ usos.csv                     ← usos nos pratos: quantidade + custo da linha
├─ src/cmv/
│  ├─ units.py                     ← conversão de peso para gramas
│  ├─ model.py                     ← Preparo, Uso
│  ├─ loader.py                    ← CSV → modelo
│  ├─ standardize.py               ← núcleo: conferência de custo + reversão
│  ├─ report.py                    ← relatório + prova de custo por prato
│  └─ cli.py
├─ tests/                          ← unittest (stdlib), 9 testes
└─ docs/method.md                  ← as regras e a matemática, explicadas
```

## Nota

Reconstrução independente com dados 100% fictícios; nenhum dado ou artefato
corporativo real. A rotina profissional original rodava em Google Apps Script
sobre as planilhas de fichas técnicas de duas marcas (mais de 130 preparos e
centenas de usos em cada), sempre em cópia, com a mesma lógica de conferência
e reversão; parte dos preparos ficou sinalizada para revisão manual. Aqui a
lógica está isolada em Python para ser fácil de rodar e conferir.
