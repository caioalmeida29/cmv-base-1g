# Método: padronização base 1g com prova de invariância

## O problema de custo

Numa ficha técnica, um **preparo** (ex.: um molho) é uma receita intermediária:
custa um valor para produzir um lote e esse lote **rende** uma quantidade
(ex.: R$ 30,00 rendendo 3 kg). Cada **prato** usa uma quantidade desse preparo,
e a ficha registra o **custo daquela linha**.

O problema: os preparos vinham em bases heterogêneas (uns em kg, outros em
porção, com fórmulas desalinhadas). Isso deixa o custo **não comparável** entre
preparos e a base de CMV suja. A meta é reexpressar tudo numa **base única de
1 grama**, **sem alterar o custo total de nenhum prato**.

## A matemática

Para um preparo:

```
custo_por_grama = custo_total_do_lote / rendimento_em_gramas
```

Para cada uso num prato:

```
custo_do_uso = custo_por_grama × quantidade_em_gramas
```

Se os dados estão consistentes, esse `custo_do_uso` recalculado **reproduz** o
custo que já está registrado na ficha. Reexpressar a base (custo por grama +
quantidade em gramas) **não muda** o custo, só padroniza a unidade. Essa é a
invariância que o programa **prova**, linha a linha.

## O desenho fail-safe

O risco: se uma linha estiver inconsistente (fórmula errada, base trocada), o
recalculo **não** vai bater com o registrado. Nesse caso o programa **não tenta
consertar**, ele não sabe qual valor é o certo. Em vez disso:

1. **Prova por uso:** compara o custo recalculado com o registrado, com
   tolerância de **R$ 0,01** (arredondamento).
2. **Reversão atômica por preparo:** se **qualquer** uso de um preparo falha na
   prova, o preparo **inteiro** volta ao estado original e é sinalizado para
   revisão manual. Nunca fica meio-padronizado (uns usos em base 1g, outros
   não), isso deixaria a ficha num estado pior que o inicial.
3. **Só aplica o que provou:** um prato só tem sua linha reexpressa se o
   preparo passou em todos os usos.

Consequência: **o custo total de nenhum prato pode mudar**. Ou a mudança é
comprovadamente neutra em custo, ou não acontece.

## Os três padrões-problema (dados sujos)

- **Padrão A, prova falha (base/fórmula trocada):** o custo registrado não bate
  com o recalculado (ex.: alguém multiplicou o preço por kg pela quantidade em
  gramas → 1000× maior). Preparo revertido.
- **Padrão B, rendimento sem unidade de peso:** não dá para achar o custo por
  grama. Preparo revertido.
- **Padrão C, quantidade ausente/zero ou unidade não-peso no uso:** não dá para
  converter aquele uso para gramas. Preparo revertido.

## Idempotência

Rodar de novo sobre a saída não muda nada: um preparo já em base 1g (unidade
"g", custo preservado) passa na prova trivialmente. Isso torna o processo
seguro para repetir sem medo de acumular erro.
