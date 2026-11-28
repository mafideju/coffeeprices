# Modelo de dados (Fase C)

Arquivos de entrada e de saída, com as colunas. Todos em UTF-8, separador vírgula, sem índice. Chave de tempo: `mes` (primeiro dia do mês, `AAAA-MM-01`).

## Entradas já existentes (não mudam, exceto onde indicado)

| Arquivo | Conteúdo | Mudança na Fase C |
|---|---|---|
| `dados/brutos/CMO-Historical-Data-Monthly.xlsx` | Pink Sheet do Banco Mundial | nenhuma; passa a ser lida também a coluna "Coffee, Robusta" |
| `dados/brutos/arabica.csv` | `mes`, `arabica_usd_kg` | nenhuma (conferido por hash) |
| `dados/processados/dataset_mensal.csv` | 129 linhas, 49 colunas (2016-01 a 2026-09) | +4 colunas do robusta (53); colunas antigas idênticas |
| `dados/processados/modelagem_treino.csv` | `mes`, 13 variáveis, `alvo_alta`, `alvo_acum_12m` (72 linhas) | nenhuma |
| `dados/processados/modelagem_teste.csv` | idem (33 linhas) | nenhuma |
| `dados/processados/modelos_treinados.joblib` | `{"pipelines": {4 modelos}, "baselines": {...}}` | nenhuma (só leitura) |
| `relatorio/tabelas/validacao_cruzada.csv`, `hiperparametros_escolhidos.csv`, `metricas_classificacao.csv`, `metricas_regressao.csv`, `previsoes_teste.csv`, `importancia_variaveis.csv` | saídas da Fase B | nenhuma (só leitura) |

## Novos arquivos de dados

### `dados/brutos/robusta.csv` (05)
`mes`, `robusta_usd_kg` (US$/kg). De 2015-01 em diante, como o arábica (`ANO_COLETA_INICIO`).

### Colunas novas em `dataset_mensal.csv` (06)
`robusta_usd_kg`, `robusta_usd_kg_var3m`, `robusta_usd_kg_var6m`, `robusta_usd_kg_var12m` (variação percentual em relação a 3, 6 e 12 meses antes; só passado).

### `dados/processados/dataset_mensal_faseB_backup.csv`
Cópia de `dataset_mensal.csv` feita antes da mudança do `06`, para comparar as 49 colunas antigas.

### `dados/processados/modelos_treinados_robusta.joblib` (15)
`{"features": FEATURES_MODELO_ROBUSTA, "pipelines": {"logistica", "ridge", "rf_classificacao", "rf_regressao"}, "hiperparametros": {...}}`. Mesmo formato do arquivo da Fase B, em arquivo separado; não substitui nada.

## Tabelas (`relatorio/tabelas/`)

### `metricas_classificacao_completas.csv` (12) — 4 linhas
`modelo`, `acuracia`, `precisao_alta`, `recall_alta`, `f1_alta`, `precisao_queda`, `recall_queda`, `f1_queda`, `macro_f1`, `acuracia_balanceada`, `VN`, `FP`, `FN`, `VP`, `auc_roc` (`n/d` nos baselines), `n_teste`, `aviso`.
Conferências: acurácia 0,6970 / 0,3636 / 0,5455 / 0,5758 e F1 da alta 0,8214 / 0,5116 / 0,6512 / 0,6818 (maioria, persistência do sinal, logística, RF).

### `previsoes_teste_proba.csv` (12) — 33 linhas
`mes`, `alvo_alta`, `alvo_acum_12m`, `previsto_logistica`, `proba_alta_logistica`, `previsto_rf_classificacao`, `proba_alta_rf_classificacao`.

### `diagnostico_treino_cv_teste.csv` (13) — 20 linhas
`tarefa`, `modelo`, `metrica`, `melhor` (`maior` ou `menor`), `treino`, `validacao_cruzada`, `teste`, `diferenca_treino_menos_teste`.
Classificação (4 modelos): `macro_f1`, `acuracia_balanceada`, `acuracia`. Regressão (4 modelos): `rmse`, `mae`.

### `erros_rf_classificacao.csv` (14) — 33 linhas
`mes`, `real` (1 = alta, 0 = queda), `previsto`, `proba_alta`, `alvo_acum_12m`, `tipo` (VP, VN, FP, FN).

### `erros_resumo.csv` (14)
`modelo` (`rf_classificacao`, `logistica`), `recorte` (`ano`, `tipo`, `total`), `valor` (2023, 2024, 2025; FP, FN; `teste`), `n_meses`, `VP`, `VN`, `FP`, `FN`, `n_erros`, `alvo_medio_erros`, `alvo_max_erros`, `alvo_max_abs_erros`.
Nas linhas de recorte `tipo`, só `n_erros` e as três colunas de alvo são preenchidas.

### `correlacao_arabica_robusta.csv` (15)
`serie` (`nivel`, `var6m`, `var12m`), `periodo` (`treino 2016-01 a 2021-12`, `todo o periodo`), `n_meses`, `correlacao` (Pearson).
Nota para o relatório: a correlação entre níveis de séries com tendência tende a ser alta sem significar relação causal.

### `sensibilidade_robusta.csv` (15)
`tarefa`, `modelo`, `etapa` (`cv` ou `teste`), `metrica`, `base` (13 variáveis), `com_robusta` (15 variáveis), `diferenca` (`com_robusta - base`), `hiperparametros_base`, `hiperparametros_robusta`.
Classificação: `macro_f1` (cv e teste), `acuracia_balanceada`, `acuracia`, `auc_roc` (teste). Regressão: `rmse` (cv e teste), `mae` (teste). Só os 4 modelos treináveis (os baselines não dependem das variáveis).

### `previsao_lote_<AAAA-MM>.csv` (16)
`mes`, `modelo`, `papel` (`final` para `rf_classificacao`; `comparacao` para `logistica`), `classe_prevista` (1 = alta, 0 = queda), `proba_alta`, `janela_prevista` (t+1 a t+12), `rotulo` (`indicativa`), `aviso` (preenchido se o mês já tem alvo conhecido).

### `monitoramento_drift_<AAAA-MM>.csv` (16) — 13 linhas
`mes`, `variavel`, `valor`, `media_treino`, `desvio_treino`, `z`, `alerta` (`sim` se `abs(z) > LIMITE_DRIFT_Z`, senão vazio).

## Figuras (`relatorio/figuras/`)

| Arquivo | Script | Conteúdo |
|---|---|---|
| `13_curvas_roc.png` | 12 | curvas ROC da logística e do RF, com a diagonal e o aviso do teste |
| `14_treino_cv_teste.png` | 13 | macro-F1 e RMSE no treino, na validação cruzada e no teste |
| `15_erros_rf_no_tempo.png` | 14 | série real de `alvo_acum_12m` e meses de acerto, FP e FN do RF |
| `16_arabica_vs_robusta.png` | 15 | arábica e robusta em base 100 (2016-01) |
| `17_painel_previsao.png`, `18_painel_metricas.png`, `19_painel_drift.png`, `19_painel_drift_close.png` | autor | capturas do painel (a `_close` é o detalhe das 13 linhas da tabela de drift) |

## Entidades e relações

- **Modelo congelado** (8) → origem dos arquivos `12`, `13`, `14` e `16`; nunca modificado.
- **Variante com robusta** (4 modelos, 15 variáveis) → compara com o modelo congelado correspondente em `sensibilidade_robusta.csv`; não é usada por `16` nem pelo painel.
- **Registro de erro mensal** → derivado de `previsoes_teste_proba.csv`; alimenta `erros_*` e a figura 15.
- **Previsão indicativa** e **alerta de drift** → mesma chave (`mes`); lidos pelo painel, que usa o mais recente.

## Regras de validação

- Treino 72 linhas e teste 33 (`TAMANHOS_ESPERADOS`); nenhum NaN nas 13 (ou 15) variáveis.
- `classes_ == [0, 1]` antes de calcular probabilidades.
- `12`: macro-F1, acurácia balanceada e matriz iguais às do `10` (até 1e-12); acurácia e F1 da alta iguais às conferências (1e-4).
- `13`: macro-F1 e RMSE da validação cruzada refeitos iguais a `validacao_cruzada.csv` (até 1e-12); senão, para sem gravar.
- `15`: notas da validação cruzada com as 13 variáveis iguais a `validacao_cruzada.csv` antes de rodar a variante; só grava arquivos com sufixo `_robusta`; o SHA-256 de `validacao_cruzada.csv`, `hiperparametros_escolhidos.csv` e `modelos_treinados.joblib` é igual antes e depois; `config.FEATURES_MODELO` restaurado (num `try/finally`).
- `16`: mês sem as 13 variáveis completas: erro claro, sem preenchimento.
- Soma VP + VN + FP + FN = 33 para cada modelo.
