# Interfaces com o usuário (Fase C)

O projeto não tem API. As interfaces são a linha de comando do script `16` e o painel. Os formatos dos arquivos estão em `../data-model.md`.

## `python src/16_prever_lote.py [AAAA-MM]`

| Item | Contrato |
|---|---|
| Argumento | opcional: um mês `AAAA-MM`. Sem argumento, usa o último mês de `dataset_mensal.csv` com as 13 variáveis completas |
| Entradas | `dados/processados/dataset_mensal.csv`, `dados/processados/modelos_treinados.joblib` |
| Saídas | `relatorio/tabelas/previsao_lote_<AAAA-MM>.csv` e `relatorio/tabelas/monitoramento_drift_<AAAA-MM>.csv` |
| Impressão | mês escolhido, janela prevista, classe e probabilidade de alta do RF final, previsão da logística, o rótulo "indicativa", a lista de variáveis com alerta de drift (ou "nenhum alerta") |
| Saída 0 | previsão feita |
| Saída 1 | argumento fora do formato, mês ausente do dataset, ou qualquer das 13 variáveis ausente no mês; mensagem explica o motivo; nada é gravado e nada é inventado |
| Aviso | mês com alvo conhecido: imprime que não é previsão genuína (o resultado é gravado na coluna `aviso`) |
| Não faz | treinar, ler o teste (`modelagem_teste.csv`) ou baixar dados |

## `streamlit run app/painel.py`

Só leitura: não treina nem grava. Se um arquivo necessário não existir, mostra um aviso com o script a rodar e para.

| Aba | Conteúdo | Fonte |
|---|---|---|
| Previsão | (a) série mensal do IPCA do café moído (`variacao_mensal`) e variação em 12 meses (`acum12_passado`); (b) previsão do último mês: classe, probabilidade de alta, aviso "resultado indicativo", logística para comparação | `dataset_mensal.csv`, `previsao_lote_*.csv` (mais recente) |
| Métricas e variáveis | (c) tabela de métricas completas dos 4 modelos de classificação com a ressalva da acurácia simples, e matriz de confusão do RF; (d) importância das variáveis do RF (e da logística), hiperparâmetros do RF final | `metricas_classificacao_completas.csv`, `importancia_variaveis.csv`, `modelos_treinados.joblib` |
| Drift | (e) z-score das 13 variáveis do mês previsto, com os alertas (`abs(z) > 3`) destacados | `monitoramento_drift_*.csv` (mesmo mês da previsão) |
| Limitações | (f) texto curto: amostra de teste pequena (33 linhas, cerca de 3 janelas independentes); RF escolhido depois do teste, com a validação cruzada favorecendo a logística (0,7778 contra 0,5982); só arábica no modelo principal, café moído é blend; previsões indicativas; dados até 2026-09 | texto fixo |

Capturas pelo autor depois de abrir o painel: `17_painel_previsao.png` (aba Previsão), `18_painel_metricas.png` (aba Métricas e variáveis), `19_painel_drift.png` (aba Drift) e `19_painel_drift_close.png` (detalhe com as 13 linhas da tabela de drift, que exige rolagem).
