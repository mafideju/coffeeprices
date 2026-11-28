# Pacote de retorno da Fase C (métricas completas, robusta, implantação e testes)

Gerado em 2026-11-28 para o outro chat (metodologia e relatório). Todos os números abaixo foram copiados das saídas reais dos scripts, dos testes e das tabelas em `relatorio/tabelas/`. Nada foi resumido ou inventado. Os resultados do teste (33 linhas, cerca de 3 janelas independentes) são **indicativos**.

**Ressalva da acurácia simples:** A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda.

**Ressalva do modelo final:** o modelo final para implantação é o Random Forest de classificação (`rf_classificacao`), escolhido pelo autor em 2026-11-28, **depois** da avaliação no teste. A validação cruzada favoreceu a regressão logística (macro-F1 agrupado 0,7778 contra 0,5982).

**Ressalva da amostra:** o teste tem 33 linhas (cerca de 3 janelas independentes de 12 meses), e os meses errados não são independentes, porque as janelas de 12 meses se sobrepõem.

## 1. Resumo da Fase C

- **Fase B reproduzida antes de qualquer script novo (RF-01):** macro-F1, acurácia balanceada e RMSE dos 8 modelos dentro de 1e-4 dos valores esperados; hashes dos arquivos da Fase B idênticos. As 13 variáveis, as grades, os pesos e a semente 42 não mudaram.
- **Métricas completas (script 12):** o RF tem acurácia menor que a do baseline de maioria (0,5758 contra 0,6970), mas acerta 4 das 10 quedas, e o baseline nenhuma. AUC-ROC: RF 0,6696 e logística 0,6261.
- **Overfitting (script 13):** forte. A logística vai de 1,0000 (treino) a 0,7778 (validação cruzada) e 0,4995 (teste) em macro-F1; o RF, de 0,9855 a 0,5982 e 0,5227. Os baselines também pioram no teste, então há mudança de regime além do overfitting.
- **Erros (script 14):** o RF errou 14 dos 33 meses (8 FN e 6 FP), que são na prática dois episódios: 2023-05 a 2023-12 (FN) e 2025-04 a 2025-09 (FP).
- **Robusta (script 15):** a correlação entre as variações de arábica e robusta no treino é 0,7568 (6 meses) e 0,7037 (12 meses). A variante com robusta melhora o teste (RF: macro-F1 0,5227 para 0,6330, AUC 0,6696 para 0,7391, RMSE da regressão 38,4511 para 27,3014), mas a validação cruzada quase não confirma (logística 0,7778 para 0,7498; RF 0,5982 para 0,6453; RMSE do RF de regressão 34,6335 para 34,6379). A variante **não substitui** o modelo final nem as 13 variáveis.
- **Previsão em lote (script 16):** para 2026-09, o RF e a logística preveem **queda** (probabilidade de alta 0,1638 e 0,0162), com **0 alertas de drift** em 13 variáveis (maior |z| = 1,84). Previsão indicativa.
- **Painel e testes:** painel Streamlit só de leitura (`streamlit run app/painel.py`); 53 testes pytest passam.

## 2. Verificação da reprodução (RF-01, SC-010 e SC-011)

- RF-01 (T002): os scripts 06, 08, 09 e 10 reproduziram as 12 métricas esperadas dentro de 1e-4 (as diferenças de até 0,000048 vêm só do arredondamento dos valores esperados para 4 casas), e os 17 arquivos conferidos ficaram com hash SHA-256 idêntico.
- SC-011 (final): os scripts 05 a 16, rodados em sequência a partir do snapshot de `dados/brutos/` (cópia da pasta `dados/brutos/` de 2026-11-28, guardada pelo autor fora do repositório), deixaram os **56 arquivos** de `dados/` e `relatorio/` (tabelas e figuras) com hash idêntico ao anterior, e `git status --short relatorio` saiu **vazio**.
- SC-010: rodar de novo os scripts 12 a 16 não alterou nenhuma tabela.
- Critério de tabelas: as 13 tabelas da Fase B continuam byte a byte iguais; `valores_ausentes.csv` tem a versão do T003 (4 linhas a mais, do robusta, com 0 ausentes); as tabelas novas são acréscimos.

## 3. Saída completa do script 12 (`src/12_metricas_completas.py`)

```text
Teste: 33 linhas (2023-01 a 2025-09)
AVISO: resultados indicativos: teste com 33 linhas (cerca de 3 janelas independentes)

Conferência OK: matrizes e métricas iguais à Fase B; acurácia e F1 da alta dentro de 0.0001 do esperado.

Métricas completas no teste (classe alta = 1, queda = 0):
modelo              baseline_maioria baseline_persistencia_sinal logistica rf_classificacao
acuracia                      0.6970                      0.3636    0.5455           0.5758
precisao_alta                 0.6970                      0.5500    0.7000           0.7143
recall_alta                   1.0000                      0.4783    0.6087           0.6522
f1_alta                       0.8214                      0.5116    0.6512           0.6818
precisao_queda                0.0000                      0.0769    0.3077           0.3333
recall_queda                  0.0000                      0.1000    0.4000           0.4000
f1_queda                      0.0000                      0.0870    0.3478           0.3636
macro_f1                      0.4107                      0.2993    0.4995           0.5227
acuracia_balanceada           0.5000                      0.2891    0.5043           0.5261
VN                                 0                           1         4                4
FP                                10                           9         6                6
FN                                 0                          12         9                8
VP                                23                          11        14               15
auc_roc                          n/d                         n/d    0.6261           0.6696

A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda.
As métricas complementares não mudam nenhuma decisão de modelagem.

Gravados: metricas_classificacao_completas.csv, previsoes_teste_proba.csv em relatorio\tabelas
Figura: relatorio\figuras\13_curvas_roc.png
```

## 4. Saída completa do script 13 (`src/13_diagnostico_overfitting.py`)

```text
Conferência da validação cruzada (refeito contra validacao_cruzada.csv):
  baseline_maioria             macro_f1 refeito 0.1429 | arquivo 0.1429 | OK
  baseline_persistencia_sinal  macro_f1 refeito 0.6250 | arquivo 0.6250 | OK
  logistica                    macro_f1 refeito 0.7778 | arquivo 0.7778 | OK
  rf_classificacao             macro_f1 refeito 0.5982 | arquivo 0.5982 | OK
  baseline_media               rmse     refeito 32.9699 | arquivo 32.9699 | OK
  baseline_persistencia        rmse     refeito 28.7096 | arquivo 28.7096 | OK
  ridge                        rmse     refeito 31.5008 | arquivo 31.5008 | OK
  rf_regressao                 rmse     refeito 34.6335 | arquivo 34.6335 | OK

AVISO: resultados indicativos: teste com 33 linhas (cerca de 3 janelas independentes)
Diagnóstico treino x validação cruzada x teste (diferença = treino menos teste):
       tarefa                      modelo             metrica melhor  treino  validacao_cruzada   teste  diferenca_treino_menos_teste
classificacao            baseline_maioria            macro_f1  maior  0.3793             0.1429  0.4107                       -0.0314
classificacao            baseline_maioria acuracia_balanceada  maior  0.5000             0.1000  0.5000                        0.0000
classificacao            baseline_maioria            acuracia  maior  0.6111             0.1667  0.6970                       -0.0859
classificacao baseline_persistencia_sinal            macro_f1  maior  0.6494             0.6250  0.2993                        0.3501
classificacao baseline_persistencia_sinal acuracia_balanceada  maior  0.6494             0.8000  0.2891                        0.3602
classificacao baseline_persistencia_sinal            acuracia  maior  0.6667             0.6667  0.3636                        0.3030
classificacao                   logistica            macro_f1  maior  1.0000             0.7778  0.4995                        0.5005
classificacao                   logistica acuracia_balanceada  maior  1.0000             0.9000  0.5043                        0.4957
classificacao                   logistica            acuracia  maior  1.0000             0.8333  0.5455                        0.4545
classificacao            rf_classificacao            macro_f1  maior  0.9855             0.5982  0.5227                        0.4628
classificacao            rf_classificacao acuracia_balanceada  maior  0.9886             0.6333  0.5261                        0.4625
classificacao            rf_classificacao            acuracia  maior  0.9861             0.7222  0.5758                        0.4104
    regressao              baseline_media                rmse  menor 21.9507            32.9699 35.0413                      -13.0906
    regressao              baseline_media                 mae  menor 17.4001            24.4524 28.9124                      -11.5123
    regressao       baseline_persistencia                rmse  menor 22.5864            28.7096 55.8725                      -33.2861
    regressao       baseline_persistencia                 mae  menor 16.5647            22.2620 46.7783                      -30.2136
    regressao                       ridge                rmse  menor 16.2008            31.5008 37.9301                      -21.7293
    regressao                       ridge                 mae  menor 12.3424            22.4533 32.3103                      -19.9680
    regressao                rf_regressao                rmse  menor 12.8502            34.6335 38.4511                      -25.6009
    regressao                rf_regressao                 mae  menor  9.6191            25.1085 32.4723                      -22.8532

Gravados: diagnostico_treino_cv_teste.csv (20 linhas) em relatorio\tabelas
Figura: relatorio\figuras\14_treino_cv_teste.png
```

## 5. Saída completa do script 14 (`src/14_analise_erros.py`)

```text
Previsões do teste: 33 meses (2023-01 a 2025-09)
AVISO: resultados indicativos: teste com 33 linhas (cerca de 3 janelas independentes)

Conferência OK: RF com VP 15, VN 4, FP 6, FN 8 (iguais à matriz do T004); 14 erros no total.

Meses do rf_classificacao (um por linha):
       mes  ano  real  previsto  proba_alta  alvo_acum_12m tipo
2023-01-01 2023     0         0      0.2378        -8.4974   VN
2023-02-01 2023     0         0      0.1370        -7.4538   VN
2023-03-01 2023     0         0      0.1276        -5.1164   VN
2023-04-01 2023     0         0      0.1481        -1.5937   VN
2023-05-01 2023     1         0      0.2237         2.4892   FN
2023-06-01 2023     1         0      0.2535         5.5841   FN
2023-07-01 2023     1         0      0.1438        10.7871   FN
2023-08-01 2023     1         0      0.1863        16.6357   FN
2023-09-01 2023     1         0      0.1966        22.6491   FN
2023-10-01 2023     1         0      0.0994        29.1560   FN
2023-11-01 2023     1         0      0.2173        32.6561   FN
2023-12-01 2023     1         0      0.4299        39.5967   FN
2024-01-01 2024     1         1      0.5762        50.3435   VP
2024-02-01 2024     1         1      0.5311        66.1865   VP
2024-03-01 2024     1         1      0.5677        77.7939   VP
2024-04-01 2024     1         1      0.8033        80.2086   VP
2024-05-01 2024     1         1      0.8449        82.2473   VP
2024-06-01 2024     1         1      0.9084        77.8782   VP
2024-07-01 2024     1         1      0.9034        70.5061   VP
2024-08-01 2024     1         1      0.9263        60.8545   VP
2024-09-01 2024     1         1      0.9276        54.5453   VP
2024-10-01 2024     1         1      0.9266        48.1263   VP
2024-11-01 2024     1         1      0.8865        42.7849   VP
2024-12-01 2024     1         1      0.8963        35.6450   VP
2025-01-01 2025     1         1      0.8872        23.4749   VP
2025-02-01 2025     1         1      0.8161        10.1320   VP
2025-03-01 2025     1         1      0.8715         0.5385   VP
2025-04-01 2025     0         1      0.8647        -5.9858   FP
2025-05-01 2025     0         1      0.8324       -12.2510   FP
2025-06-01 2025     0         1      0.8088       -15.9857   FP
2025-07-01 2025     0         1      0.5163       -17.2079   FP
2025-08-01 2025     0         1      0.5207       -16.9455   FP
2025-09-01 2025     0         1      0.6089       -17.8015   FP

Resumo por ano e tipo de erro - rf_classificacao (média e máximo de alvo_acum_12m nos meses errados):
  ano tipo  n_meses media_alvo_acum_12m max_alvo_acum_12m max_abs_alvo_acum_12m
 2023   VP        0                                                            
 2023   VN        4                                                            
 2023   FP        0                                                            
 2023   FN        8               19.94              39.6                  39.6
 2023 ERRO        8               19.94              39.6                  39.6
 2024   VP       12                                                            
 2024   VN        0                                                            
 2024   FP        0                                                            
 2024   FN        0                                                            
 2024 ERRO        0                                                            
 2025   VP        3                                                            
 2025   VN        0                                                            
 2025   FP        6              -14.36             -5.99                  17.8
 2025   FN        0                                                            
 2025 ERRO        6              -14.36             -5.99                  17.8
todos   VP       15                                                            
todos   VN        4                                                            
todos   FP        6              -14.36             -5.99                  17.8
todos   FN        8               19.94              39.6                  39.6
todos ERRO       14                5.24              39.6                  39.6

Resumo por ano e tipo de erro - logistica (média e máximo de alvo_acum_12m nos meses errados):
  ano tipo  n_meses media_alvo_acum_12m max_alvo_acum_12m max_abs_alvo_acum_12m
 2023   VP        0                                                            
 2023   VN        4                                                            
 2023   FP        0                                                            
 2023   FN        8               19.94              39.6                  39.6
 2023 ERRO        8               19.94              39.6                  39.6
 2024   VP       11                                                            
 2024   VN        0                                                            
 2024   FP        0                                                            
 2024   FN        1               50.34             50.34                 50.34
 2024 ERRO        1               50.34             50.34                 50.34
 2025   VP        3                                                            
 2025   VN        0                                                            
 2025   FP        6              -14.36             -5.99                  17.8
 2025   FN        0                                                            
 2025 ERRO        6              -14.36             -5.99                  17.8
todos   VP       14                                                            
todos   VN        4                                                            
todos   FP        6              -14.36             -5.99                  17.8
todos   FN        9               23.32             50.34                 50.34
todos ERRO       15                8.25             50.34                 50.34

Gravados: erros_rf_classificacao.csv (33 linhas) e erros_resumo.csv (40 linhas)
Figura: relatorio\figuras\15_erros_rf_no_tempo.png
```

## 6. Saída completa do script 15 (`src/15_sensibilidade_robusta.py`)

```text
SHA-256 dos arquivos da Fase B ANTES:
  validacao_cruzada.csv              eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582
  hiperparametros_escolhidos.csv     4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88
  modelos_treinados.joblib           36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44

Treino 72 linhas e teste 33 linhas, as mesmas da Fase B, com 15 variáveis na variante.
Validação cruzada temporal: TimeSeriesSplit(n_splits=3, test_size=12, gap=12)
  Divisão 1: treino 24 linhas (2016-01 a 2017-12), alta 14 e queda 10 | validação 12 linhas (2019-01 a 2019-12), alta 6 e queda 6
  AVISO: o treino da divisão 1 tem só 24 linhas (menos de 30); resultado instável.
  Divisão 2: treino 36 linhas (2016-01 a 2018-12), alta 14 e queda 22 | validação 12 linhas (2020-01 a 2020-12), alta 12 e queda 0
  Divisão 3: treino 48 linhas (2016-01 a 2019-12), alta 20 e queda 28 | validação 12 linhas (2021-01 a 2021-12), alta 12 e queda 0
Verificação prévia OK: com as 13 variáveis, as 21 notas e as escolhas reproduzem validacao_cruzada.csv (diferença máxima permitida 1e-12).

logistica com robusta (nota agrupada da validação cruzada):
  {'C': 0.01}                                   0.6486 
  {'C': 0.1}                                    0.7498 <- escolhida
  {'C': 1}                                      0.7778 
  {'C': 10}                                     0.7498 

rf_classificacao com robusta (nota agrupada da validação cruzada):
  {'max_depth': 2, 'min_samples_leaf': 10}      0.4000 
  {'max_depth': 2, 'min_samples_leaf': 5}       0.6453 <- escolhida
  {'max_depth': 3, 'min_samples_leaf': 10}      0.4000 
  {'max_depth': 3, 'min_samples_leaf': 5}       0.6453 
  {'max_depth': 4, 'min_samples_leaf': 10}      0.4000 
  {'max_depth': 4, 'min_samples_leaf': 5}       0.6453 

ridge com robusta (nota agrupada da validação cruzada):
  {'alpha': 1000}                               32.4424 
  {'alpha': 100}                                31.2784 <- escolhida
  {'alpha': 10}                                 32.5388 
  {'alpha': 1}                                  34.7574 
  {'alpha': 0.1}                                35.6588 

rf_regressao com robusta (nota agrupada da validação cruzada):
  {'max_depth': 2, 'min_samples_leaf': 10}      34.6379 <- escolhida
  {'max_depth': 2, 'min_samples_leaf': 5}       33.8683 
  {'max_depth': 3, 'min_samples_leaf': 10}      34.6379 
  {'max_depth': 3, 'min_samples_leaf': 5}       33.8364 
  {'max_depth': 4, 'min_samples_leaf': 10}      34.6379 
  {'max_depth': 4, 'min_samples_leaf': 5}       33.8327 

AVISO: resultados indicativos: teste com 33 linhas (cerca de 3 janelas independentes)

Correlação de Pearson, arábica x robusta:
 serie                            periodo  correlacao_pearson  n_meses
niveis         treino (2016-01 a 2021-12)              0.5266       72
niveis todo o periodo (2016-01 a 2026-09)              0.8648      129
 var6m         treino (2016-01 a 2021-12)              0.7568       72
 var6m todo o periodo (2016-01 a 2026-09)              0.6252      129
var12m         treino (2016-01 a 2021-12)              0.7037       72
var12m todo o periodo (2016-01 a 2026-09)              0.6140      129

Base (13 variáveis) x com robusta (15 variáveis): nota agrupada na CV e métricas no teste
       tarefa           modelo             metrica    base  robusta  diferenca_robusta_menos_base
classificacao        logistica    nota_cv_macro_f1  0.7778   0.7498                       -0.0280
classificacao        logistica            macro_f1  0.4995   0.5662                        0.0667
classificacao        logistica acuracia_balanceada  0.5043   0.5761                        0.0717
classificacao        logistica            acuracia  0.5455   0.6061                        0.0606
classificacao        logistica             f1_alta  0.6512   0.6977                        0.0465
classificacao        logistica             auc_roc  0.6261   0.6957                        0.0696
classificacao rf_classificacao    nota_cv_macro_f1  0.5982   0.6453                        0.0471
classificacao rf_classificacao            macro_f1  0.5227   0.6330                        0.1102
classificacao rf_classificacao acuracia_balanceada  0.5261   0.6478                        0.1217
classificacao rf_classificacao            acuracia  0.5758   0.6667                        0.0909
classificacao rf_classificacao             f1_alta  0.6818   0.7442                        0.0624
classificacao rf_classificacao             auc_roc  0.6696   0.7391                        0.0696
    regressao            ridge        nota_cv_rmse 31.5008  31.2784                       -0.2223
    regressao            ridge                rmse 37.9301  32.2740                       -5.6561
    regressao            ridge                 mae 32.3103  27.6930                       -4.6174
    regressao     rf_regressao        nota_cv_rmse 34.6335  34.6379                        0.0044
    regressao     rf_regressao                rmse 38.4511  27.3014                      -11.1497
    regressao     rf_regressao                 mae 32.4723  23.0006                       -9.4718

Hiperparâmetros escolhidos (base | robusta):
  logistica          {'C': 1} | {'C': 0.1}
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 5} | {'max_depth': 2, 'min_samples_leaf': 5}
  ridge              {'alpha': 100} | {'alpha': 100}
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 10} | {'max_depth': 2, 'min_samples_leaf': 10}

(1) Variação em 12 meses (%) de arábica e robusta, 2023-05 a 2023-12:
    mes  arabica_usd_kg_var12m  robusta_usd_kg_var12m
2023-05                 -15.51                  18.94
2023-06                 -24.21                  27.07
2023-07                 -24.29                  27.15
2023-08                 -30.41                  13.64
2023-09                 -31.36                  10.98
2023-10                 -23.44                  15.42
2023-11                  -7.84                  32.35
2023-12                   0.43                  45.85

(2) Erros por ano e tipo, RF base contra RF com robusta (e logística, para comparação):
  logistica:
  ano  VP_base  VN_base  FP_base  FN_base  VP_robusta  VN_robusta  FP_robusta  FN_robusta
 2023        0        4        0        8           0           4           0           8
 2024       11        0        0        1          12           0           0           0
 2025        3        0        6        0           3           1           5           0
todos       14        4        6        9          15           5           5           8
  rf_classificacao:
  ano  VP_base  VN_base  FP_base  FN_base  VP_robusta  VN_robusta  FP_robusta  FN_robusta
 2023        0        4        0        8           1           4           0           7
 2024       12        0        0        0          12           0           0           0
 2025        3        0        6        0           3           2           4           0
todos       15        4        6        8          16           6           4           7
  Meses do RF em que o tipo mudou entre base e robusta: 3
    mes  alvo_acum_12m tipo_base  proba_alta_base tipo_robusta  proba_alta_robusta
2023-12        39.5967        FN           0.4299           VP              0.5757
2025-07       -17.2079        FP           0.5163           VN              0.4703
2025-08       -16.9455        FP           0.5207           VN              0.4807
  RF, 2023-05 a 2023-12 (os FN da base):
    mes  alvo_acum_12m tipo_base  proba_alta_base tipo_robusta  proba_alta_robusta
2023-05         2.4892        FN           0.2237           FN              0.4053
2023-06         5.5841        FN           0.2535           FN              0.4291
2023-07        10.7871        FN           0.1438           FN              0.3298
2023-08        16.6357        FN           0.1863           FN              0.3399
2023-09        22.6491        FN           0.1966           FN              0.3428
2023-10        29.1560        FN           0.0994           FN              0.2747
2023-11        32.6561        FN           0.2173           FN              0.2290
2023-12        39.5967        FN           0.4299           VP              0.5757

(3) Importância das variáveis
  RF de classificação, base (13 variáveis) e variante (15), importância normalizada:
                      rf_base  rf_robusta
arabica_usd_kg_var12m  0.2799      0.2603
arabica_usd_kg_var6m   0.2556      0.2015
robusta_usd_kg_var6m               0.1234
oni_l12                0.1395      0.1200
oni_l6                 0.0763      0.0727
robusta_usd_kg_var12m              0.0467
cambio_medio_var12m    0.0399      0.0448
acum12_passado         0.0414      0.0347
tempmin_anom_l6        0.0495      0.0259
tempmin_anom_l3         0.041      0.0194
chuva_anom_l3          0.0212      0.0167
cambio_medio_var6m      0.033      0.0141
chuva_anom_l6          0.0097      0.0122
mes_sen                0.0067      0.0046
mes_cos                0.0064      0.0029
  Soma da importância: arábica 0.4618 e robusta 0.1701 na variante (arábica 0.5355 na base)
  Logística (coeficientes padronizados; positivo empurra para 'alta'), variante e base:
                       coef_logistica_robusta coef_logistica_base
arabica_usd_kg_var12m                  0.6386              1.6972
arabica_usd_kg_var6m                   0.6184               1.564
oni_l12                                0.5634              1.4253
oni_l6                                 0.4080              0.9637
robusta_usd_kg_var6m                   0.3187                    
cambio_medio_var12m                    0.3063              0.6525
tempmin_anom_l6                        0.2379              0.5157
chuva_anom_l3                         -0.1180             -0.2927
robusta_usd_kg_var12m                  0.1124                    
cambio_medio_var6m                     0.1117              0.1727
acum12_passado                         0.1068              0.1967
chuva_anom_l6                         -0.1062             -0.3148
mes_cos                                0.0976              0.1867
tempmin_anom_l3                        0.0774              0.1097
mes_sen                               -0.0744             -0.3248

SHA-256 dos arquivos da Fase B DEPOIS:
  validacao_cruzada.csv              eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582  IGUAL
  hiperparametros_escolhidos.csv     4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88  IGUAL
  modelos_treinados.joblib           36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44  IGUAL
Confirmado: os três arquivos da Fase B são idênticos antes e depois. A variante não substitui o modelo final nem as 13 variáveis do modelo principal.

Gravados: sensibilidade_robusta.csv, correlacao_arabica_robusta.csv, modelos_treinados_robusta.joblib e 16_arabica_vs_robusta.png
config.FEATURES_MODELO restaurada: 13 variáveis
```

## 7. Saída completa do script 16 (`src/16_prever_lote.py`)

```text
PREVISÃO EM LOTE para 2026-09 (janela prevista: 2026-10 a 2027-09); previsão indicativa: modelo com desempenho modesto (teste com 33 linhas, cerca de 3 janelas independentes); não é recomendação de compra, venda ou estocagem.

          modelo      papel classe_prevista  proba_alta
rf_classificacao      final           queda      0.1638
       logistica comparacao           queda      0.0162

Monitoramento de drift (|z| > 3 gera alerta):
             variavel    valor  media_treino  desvio_treino       z alerta
   cambio_medio_var6m  -1.6611        3.7984        11.0224 -0.4953     ok
  cambio_medio_var12m  -4.1491        9.7460        16.6208 -0.8360     ok
 arabica_usd_kg_var6m  -1.4925        4.5682        13.6749 -0.4432     ok
arabica_usd_kg_var12m -17.7803        5.7713        20.3791 -1.1557     ok
        chuva_anom_l3   0.5756       -0.1170         1.2613  0.5491     ok
        chuva_anom_l6   0.4744       -0.1006         1.2669  0.4538     ok
      tempmin_anom_l3   0.1934        0.0489         1.3423  0.1077     ok
      tempmin_anom_l6  -0.5831        0.1462         1.3668 -0.5336     ok
               oni_l6   0.1100        0.2885         0.8982 -0.1987     ok
              oni_l12  -0.4300        0.4140         0.8630 -0.9780     ok
              mes_sen  -1.0000       -0.0000         0.7071 -1.4142     ok
              mes_cos  -0.0000       -0.0000         0.7071 -0.0000     ok
       acum12_passado -17.8015        6.8626        13.4217 -1.8376     ok

Alertas de drift: 0 de 13 variáveis; maior |z| = 1.84 (acum12_passado).
Conferência com o script 11 (previsao_ilustrativa_2026-09.csv): RF e logística com a mesma classe prevista.

Gravados: previsao_lote_2026-09.csv e monitoramento_drift_2026-09.csv em relatorio\tabelas
```

Conferência com o script 11: a classe prevista pelo RF e pela logística para 2026-09 é a mesma de `previsao_ilustrativa_2026-09.csv` (mesmo modelo, mesmo mês).

## 8. Painel (`app/painel.py`)

Execução: `streamlit run app/painel.py` (só leitura; não treina nada). Verificação automática com `streamlit.testing.v1.AppTest` (sem exceção) e `curl http://localhost:8501/_stcore/health` devolvendo `ok`; os hashes de `dados/` e `relatorio/tabelas/` ficaram iguais depois.

```text
excecoes: 0
abas: ['Previsão', 'Métricas e variáveis', 'Drift', 'Limitações']
previsao: [('rf_classificacao (modelo final)', 'Classe: queda', 'Probabilidade de alta: 16.38%'), ('logistica (comparação)', 'Classe: queda', 'Probabilidade de alta: 1.62%')]
alertas de drift: ['Nenhum alerta em 13 variáveis: todas com |z| ≤ 3 em relação à média e ao desvio do treino (mês 2026-09).']
ressalva da acuracia: ['A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda.']
aviso: ['previsão indicativa: modelo com desempenho modesto (teste com 33 linhas, cerca de 3 janelas independentes); não é recomendação de compra, venda ou estocagem']
aba Limitacoes:
1. **Teste pequeno:** 33 meses, cerca de 3 janelas independentes de 12 meses.
   Todas as métricas são indicativas.
2. **Escolha posterior ao teste:** o Random Forest foi escolhido depois da avaliação
   no teste; a validação cruzada favoreceu a regressão logística
   (macro-F1 agrupado 0,7778 contra 0,5982).
3. **Só arábica no modelo principal:** o café moído vendido no Brasil é em geral um
   blend de arábica e conilon; o robusta aparece apenas na análise de sensibilidade.
4. **Previsões indicativas:** não são recomendação de compra, venda ou estocagem.
5. **Dados até 2026-09:** o retrato dos dados é fixo; meses novos exigem nova coleta
   e podem mudar os números.
```

Capturas tiradas pelo autor em `relatorio/figuras/`:

- `17_painel_previsao.png`: aba Previsão (série, classe, probabilidade e aviso).
- `18_painel_metricas.png`: aba Métricas e variáveis (tabela completa e matriz de confusão do RF).
- `19_painel_drift.png`: aba Drift.
- `19_painel_drift_close.png`: detalhe com as 13 linhas da tabela de drift, que no painel exige rolagem.

## 9. Testes (pytest)

Comando: `python -m pytest -v` (53 testes, todos passam). Os testes só leem os dados; os hashes de `dados/` e `relatorio/tabelas/` ficaram iguais depois da execução. O teste de arquivo ausente aponta as pastas do `config` para um diretório temporário (`tmp_path` com `monkeypatch`) e confere os três formatos de mensagem: restaurar o snapshot (scripts 01 a 04), rodar o script 05 (`arabica.csv` e `robusta.csv`) e rodar o script NN (`dados/processados/` e tabelas).

```text
============================= test session starts =============================
platform win32 -- Python 3.12.2, pytest-9.2.0, pluggy-1.7.0 -- .venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: <raiz do projeto>
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0
collecting ... collected 53 items

tests/test_arquivos_ausentes.py::test_arquivos_dos_scripts_01_a_04_pedem_restaurar_o_snapshot[cambio.csv] PASSED [  1%]
tests/test_arquivos_ausentes.py::test_arquivos_dos_scripts_01_a_04_pedem_restaurar_o_snapshot[clima_pontos.csv] PASSED [  3%]
tests/test_arquivos_ausentes.py::test_arquivos_dos_scripts_01_a_04_pedem_restaurar_o_snapshot[clima_regioes.csv] PASSED [  5%]
tests/test_arquivos_ausentes.py::test_arquivos_dos_scripts_01_a_04_pedem_restaurar_o_snapshot[ipca_cafe_moido.csv] PASSED [  7%]
tests/test_arquivos_ausentes.py::test_arquivos_dos_scripts_01_a_04_pedem_restaurar_o_snapshot[oni.csv] PASSED [  9%]
tests/test_arquivos_ausentes.py::test_arabica_e_robusta_pedem_o_script_05[arabica.csv] PASSED [ 11%]
tests/test_arquivos_ausentes.py::test_arabica_e_robusta_pedem_o_script_05[robusta.csv] PASSED [ 13%]
tests/test_arquivos_ausentes.py::test_arquivos_processados_e_tabelas_pedem_o_script_certo[dataset_mensal.csv] PASSED [ 15%]
tests/test_arquivos_ausentes.py::test_arquivos_processados_e_tabelas_pedem_o_script_certo[metricas_classificacao.csv] PASSED [ 16%]
tests/test_arquivos_ausentes.py::test_arquivos_processados_e_tabelas_pedem_o_script_certo[metricas_classificacao_completas.csv] PASSED [ 18%]
tests/test_arquivos_ausentes.py::test_arquivos_processados_e_tabelas_pedem_o_script_certo[metricas_regressao.csv] PASSED [ 20%]
tests/test_arquivos_ausentes.py::test_arquivos_processados_e_tabelas_pedem_o_script_certo[modelagem_teste.csv] PASSED [ 22%]
tests/test_arquivos_ausentes.py::test_arquivos_processados_e_tabelas_pedem_o_script_certo[modelagem_treino.csv] PASSED [ 24%]
tests/test_arquivos_ausentes.py::test_arquivos_processados_e_tabelas_pedem_o_script_certo[modelos_treinados.joblib] PASSED [ 26%]
tests/test_arquivos_ausentes.py::test_mensagem_nao_traz_caminho_da_maquina PASSED [ 28%]
tests/test_arquivos_ausentes.py::test_arquivo_existente_e_devolvido PASSED [ 30%]
tests/test_divisao_temporal.py::test_tamanhos_do_treino_e_do_teste PASSED [ 32%]
tests/test_divisao_temporal.py::test_periodos_do_treino_e_do_teste PASSED [ 33%]
tests/test_divisao_temporal.py::test_meses_consecutivos_sem_buracos PASSED [ 35%]
tests/test_divisao_temporal.py::test_intervalo_de_12_meses_entre_treino_e_teste PASSED [ 37%]
tests/test_divisao_temporal.py::test_sem_sobreposicao_de_datas PASSED    [ 39%]
tests/test_divisao_temporal.py::test_alvo_do_treino_nao_alcanca_o_teste PASSED [ 41%]
tests/test_reproducao_metricas.py::test_os_oito_modelos_estao_na_conferencia PASSED [ 43%]
tests/test_reproducao_metricas.py::test_rf01_macro_f1_e_acuracia_balanceada[baseline_maioria] PASSED [ 45%]
tests/test_reproducao_metricas.py::test_rf01_macro_f1_e_acuracia_balanceada[baseline_persistencia_sinal] PASSED [ 47%]
tests/test_reproducao_metricas.py::test_rf01_macro_f1_e_acuracia_balanceada[logistica] PASSED [ 49%]
tests/test_reproducao_metricas.py::test_rf01_macro_f1_e_acuracia_balanceada[rf_classificacao] PASSED [ 50%]
tests/test_reproducao_metricas.py::test_rf01_rmse[baseline_media] PASSED [ 52%]
tests/test_reproducao_metricas.py::test_rf01_rmse[baseline_persistencia] PASSED [ 54%]
tests/test_reproducao_metricas.py::test_rf01_rmse[ridge] PASSED          [ 56%]
tests/test_reproducao_metricas.py::test_rf01_rmse[rf_regressao] PASSED   [ 58%]
tests/test_reproducao_metricas.py::test_rf02_acuracia_e_f1_da_classe_alta[baseline_maioria] PASSED [ 60%]
tests/test_reproducao_metricas.py::test_rf02_acuracia_e_f1_da_classe_alta[baseline_persistencia_sinal] PASSED [ 62%]
tests/test_reproducao_metricas.py::test_rf02_acuracia_e_f1_da_classe_alta[logistica] PASSED [ 64%]
tests/test_reproducao_metricas.py::test_rf02_acuracia_e_f1_da_classe_alta[rf_classificacao] PASSED [ 66%]
tests/test_reproducao_metricas.py::test_rf02_tabela_gravada_pelo_script_12_confere PASSED [ 67%]
tests/test_sem_vazamento.py::test_modelo_tem_13_variaveis_sem_alvo_nem_colunas_brutas PASSED [ 69%]
tests/test_sem_vazamento.py::test_oni_com_defasagem_minima_de_2_meses PASSED [ 71%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[cambio_medio_var6m] PASSED [ 73%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[cambio_medio_var12m] PASSED [ 75%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[arabica_usd_kg_var6m] PASSED [ 77%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[arabica_usd_kg_var12m] PASSED [ 79%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[chuva_anom_l3] PASSED [ 81%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[chuva_anom_l6] PASSED [ 83%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[tempmin_anom_l3] PASSED [ 84%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[tempmin_anom_l6] PASSED [ 86%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[oni_l6] PASSED [ 88%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[oni_l12] PASSED [ 90%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[mes_sen] PASSED [ 92%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[mes_cos] PASSED [ 94%]
tests/test_sem_vazamento.py::test_variavel_so_usa_dados_ate_o_mes[acum12_passado] PASSED [ 96%]
tests/test_sem_vazamento.py::test_alvo_e_o_acumulado_dos_12_meses_seguintes PASSED [ 98%]
tests/test_sem_vazamento.py::test_treino_e_teste_vem_do_dataset PASSED   [100%]

============================= 53 passed in 1.69s ==============================
```

## 10. Tabelas

As tabelas abaixo mostram os números com 4 casas decimais; a coluna `aviso` (texto de resultado indicativo) foi omitida. Os arquivos em 
elatorio/tabelas/ têm todas as colunas e a precisão completa.

### 10.1 Métricas completas de classificação no teste (`metricas_classificacao_completas.csv`)

| modelo | acuracia | precisao_alta | recall_alta | f1_alta | precisao_queda | recall_queda | f1_queda | macro_f1 | acuracia_balanceada | VN | FP | FN | VP | auc_roc | n_teste |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline_maioria | 0.6970 | 0.6970 | 1.0000 | 0.8214 | 0.0000 | 0.0000 | 0.0000 | 0.4107 | 0.5000 | 0 | 10 | 0 | 23 | n/d | 33 |
| baseline_persistencia_sinal | 0.3636 | 0.5500 | 0.4783 | 0.5116 | 0.0769 | 0.1000 | 0.0870 | 0.2993 | 0.2891 | 1 | 9 | 12 | 11 | n/d | 33 |
| logistica | 0.5455 | 0.7000 | 0.6087 | 0.6512 | 0.3077 | 0.4000 | 0.3478 | 0.4995 | 0.5043 | 4 | 6 | 9 | 14 | 0.6261 | 33 |
| rf_classificacao | 0.5758 | 0.7143 | 0.6522 | 0.6818 | 0.3333 | 0.4000 | 0.3636 | 0.5227 | 0.5261 | 4 | 6 | 8 | 15 | 0.6696 | 33 |

### 10.2 Diagnóstico treino, validação cruzada e teste (`diagnostico_treino_cv_teste.csv`)

| tarefa | modelo | metrica | melhor | treino | validacao_cruzada | teste | diferenca_treino_menos_teste |
|---|---|---|---|---|---|---|---|
| classificacao | baseline_maioria | macro_f1 | maior | 0.3793 | 0.1429 | 0.4107 | -0.0314 |
| classificacao | baseline_maioria | acuracia_balanceada | maior | 0.5000 | 0.1000 | 0.5000 | 0.0000 |
| classificacao | baseline_maioria | acuracia | maior | 0.6111 | 0.1667 | 0.6970 | -0.0859 |
| classificacao | baseline_persistencia_sinal | macro_f1 | maior | 0.6494 | 0.6250 | 0.2993 | 0.3501 |
| classificacao | baseline_persistencia_sinal | acuracia_balanceada | maior | 0.6494 | 0.8000 | 0.2891 | 0.3602 |
| classificacao | baseline_persistencia_sinal | acuracia | maior | 0.6667 | 0.6667 | 0.3636 | 0.3030 |
| classificacao | logistica | macro_f1 | maior | 1.0000 | 0.7778 | 0.4995 | 0.5005 |
| classificacao | logistica | acuracia_balanceada | maior | 1.0000 | 0.9000 | 0.5043 | 0.4957 |
| classificacao | logistica | acuracia | maior | 1.0000 | 0.8333 | 0.5455 | 0.4545 |
| classificacao | rf_classificacao | macro_f1 | maior | 0.9855 | 0.5982 | 0.5227 | 0.4628 |
| classificacao | rf_classificacao | acuracia_balanceada | maior | 0.9886 | 0.6333 | 0.5261 | 0.4625 |
| classificacao | rf_classificacao | acuracia | maior | 0.9861 | 0.7222 | 0.5758 | 0.4104 |
| regressao | baseline_media | rmse | menor | 21.9507 | 32.9699 | 35.0413 | -13.0906 |
| regressao | baseline_media | mae | menor | 17.4001 | 24.4524 | 28.9124 | -11.5123 |
| regressao | baseline_persistencia | rmse | menor | 22.5864 | 28.7096 | 55.8725 | -33.2861 |
| regressao | baseline_persistencia | mae | menor | 16.5647 | 22.2620 | 46.7783 | -30.2136 |
| regressao | ridge | rmse | menor | 16.2008 | 31.5008 | 37.9301 | -21.7293 |
| regressao | ridge | mae | menor | 12.3424 | 22.4533 | 32.3103 | -19.9680 |
| regressao | rf_regressao | rmse | menor | 12.8502 | 34.6335 | 38.4511 | -25.6009 |
| regressao | rf_regressao | mae | menor | 9.6191 | 25.1085 | 32.4723 | -22.8532 |

### 10.3 Erros do RF de classificação, mês a mês (`erros_rf_classificacao.csv`)

| mes | ano | real | previsto | proba_alta | alvo_acum_12m | tipo |
|---|---|---|---|---|---|---|
| 2023-01-01 | 2023 | 0 | 0 | 0.2378 | -8.4974 | VN |
| 2023-02-01 | 2023 | 0 | 0 | 0.1370 | -7.4538 | VN |
| 2023-03-01 | 2023 | 0 | 0 | 0.1276 | -5.1164 | VN |
| 2023-04-01 | 2023 | 0 | 0 | 0.1481 | -1.5937 | VN |
| 2023-05-01 | 2023 | 1 | 0 | 0.2237 | 2.4892 | FN |
| 2023-06-01 | 2023 | 1 | 0 | 0.2535 | 5.5841 | FN |
| 2023-07-01 | 2023 | 1 | 0 | 0.1438 | 10.7871 | FN |
| 2023-08-01 | 2023 | 1 | 0 | 0.1863 | 16.6357 | FN |
| 2023-09-01 | 2023 | 1 | 0 | 0.1966 | 22.6491 | FN |
| 2023-10-01 | 2023 | 1 | 0 | 0.0994 | 29.1560 | FN |
| 2023-11-01 | 2023 | 1 | 0 | 0.2173 | 32.6561 | FN |
| 2023-12-01 | 2023 | 1 | 0 | 0.4299 | 39.5967 | FN |
| 2024-01-01 | 2024 | 1 | 1 | 0.5762 | 50.3435 | VP |
| 2024-02-01 | 2024 | 1 | 1 | 0.5311 | 66.1865 | VP |
| 2024-03-01 | 2024 | 1 | 1 | 0.5677 | 77.7939 | VP |
| 2024-04-01 | 2024 | 1 | 1 | 0.8033 | 80.2086 | VP |
| 2024-05-01 | 2024 | 1 | 1 | 0.8449 | 82.2473 | VP |
| 2024-06-01 | 2024 | 1 | 1 | 0.9084 | 77.8782 | VP |
| 2024-07-01 | 2024 | 1 | 1 | 0.9034 | 70.5061 | VP |
| 2024-08-01 | 2024 | 1 | 1 | 0.9263 | 60.8545 | VP |
| 2024-09-01 | 2024 | 1 | 1 | 0.9276 | 54.5453 | VP |
| 2024-10-01 | 2024 | 1 | 1 | 0.9266 | 48.1263 | VP |
| 2024-11-01 | 2024 | 1 | 1 | 0.8865 | 42.7849 | VP |
| 2024-12-01 | 2024 | 1 | 1 | 0.8963 | 35.6450 | VP |
| 2025-01-01 | 2025 | 1 | 1 | 0.8872 | 23.4749 | VP |
| 2025-02-01 | 2025 | 1 | 1 | 0.8161 | 10.1320 | VP |
| 2025-03-01 | 2025 | 1 | 1 | 0.8715 | 0.5385 | VP |
| 2025-04-01 | 2025 | 0 | 1 | 0.8647 | -5.9858 | FP |
| 2025-05-01 | 2025 | 0 | 1 | 0.8324 | -12.2510 | FP |
| 2025-06-01 | 2025 | 0 | 1 | 0.8088 | -15.9857 | FP |
| 2025-07-01 | 2025 | 0 | 1 | 0.5163 | -17.2079 | FP |
| 2025-08-01 | 2025 | 0 | 1 | 0.5207 | -16.9455 | FP |
| 2025-09-01 | 2025 | 0 | 1 | 0.6089 | -17.8015 | FP |

### 10.4 Resumo dos erros por ano e tipo (`erros_resumo.csv`)

| modelo | ano | tipo | n_meses | media_alvo_acum_12m | max_alvo_acum_12m | max_abs_alvo_acum_12m |
|---|---|---|---|---|---|---|
| rf_classificacao | 2023 | VP | 0 |  |  |  |
| rf_classificacao | 2023 | VN | 4 |  |  |  |
| rf_classificacao | 2023 | FP | 0 |  |  |  |
| rf_classificacao | 2023 | FN | 8 | 19.9443 | 39.5967 | 39.5967 |
| rf_classificacao | 2023 | ERRO | 8 | 19.9443 | 39.5967 | 39.5967 |
| rf_classificacao | 2024 | VP | 12 |  |  |  |
| rf_classificacao | 2024 | VN | 0 |  |  |  |
| rf_classificacao | 2024 | FP | 0 |  |  |  |
| rf_classificacao | 2024 | FN | 0 |  |  |  |
| rf_classificacao | 2024 | ERRO | 0 |  |  |  |
| rf_classificacao | 2025 | VP | 3 |  |  |  |
| rf_classificacao | 2025 | VN | 0 |  |  |  |
| rf_classificacao | 2025 | FP | 6 | -14.3629 | -5.9858 | 17.8015 |
| rf_classificacao | 2025 | FN | 0 |  |  |  |
| rf_classificacao | 2025 | ERRO | 6 | -14.3629 | -5.9858 | 17.8015 |
| rf_classificacao | todos | VP | 15 |  |  |  |
| rf_classificacao | todos | VN | 4 |  |  |  |
| rf_classificacao | todos | FP | 6 | -14.3629 | -5.9858 | 17.8015 |
| rf_classificacao | todos | FN | 8 | 19.9443 | 39.5967 | 39.5967 |
| rf_classificacao | todos | ERRO | 14 | 5.2412 | 39.5967 | 39.5967 |
| logistica | 2023 | VP | 0 |  |  |  |
| logistica | 2023 | VN | 4 |  |  |  |
| logistica | 2023 | FP | 0 |  |  |  |
| logistica | 2023 | FN | 8 | 19.9443 | 39.5967 | 39.5967 |
| logistica | 2023 | ERRO | 8 | 19.9443 | 39.5967 | 39.5967 |
| logistica | 2024 | VP | 11 |  |  |  |
| logistica | 2024 | VN | 0 |  |  |  |
| logistica | 2024 | FP | 0 |  |  |  |
| logistica | 2024 | FN | 1 | 50.3435 | 50.3435 | 50.3435 |
| logistica | 2024 | ERRO | 1 | 50.3435 | 50.3435 | 50.3435 |
| logistica | 2025 | VP | 3 |  |  |  |
| logistica | 2025 | VN | 0 |  |  |  |
| logistica | 2025 | FP | 6 | -14.3629 | -5.9858 | 17.8015 |
| logistica | 2025 | FN | 0 |  |  |  |
| logistica | 2025 | ERRO | 6 | -14.3629 | -5.9858 | 17.8015 |
| logistica | todos | VP | 14 |  |  |  |
| logistica | todos | VN | 4 |  |  |  |
| logistica | todos | FP | 6 | -14.3629 | -5.9858 | 17.8015 |
| logistica | todos | FN | 9 | 23.3219 | 50.3435 | 50.3435 |
| logistica | todos | ERRO | 15 | 8.2480 | 50.3435 | 50.3435 |

### 10.5 Correlação arábica e robusta (`correlacao_arabica_robusta.csv`)

| serie | periodo | correlacao_pearson | n_meses |
|---|---|---|---|
| niveis | treino (2016-01 a 2021-12) | 0.5266 | 72 |
| niveis | todo o periodo (2016-01 a 2026-09) | 0.8648 | 129 |
| var6m | treino (2016-01 a 2021-12) | 0.7568 | 72 |
| var6m | todo o periodo (2016-01 a 2026-09) | 0.6252 | 129 |
| var12m | treino (2016-01 a 2021-12) | 0.7037 | 72 |
| var12m | todo o periodo (2016-01 a 2026-09) | 0.6140 | 129 |

### 10.6 Sensibilidade com robusta, base contra variante (`sensibilidade_robusta.csv`)

| tarefa | modelo | metrica | melhor | base | robusta | diferenca_robusta_menos_base | hiperparametros_base | hiperparametros_robusta |
|---|---|---|---|---|---|---|---|---|
| classificacao | logistica | nota_cv_macro_f1 | maior | 0.7778 | 0.7498 | -0.0280 | {'C': 1} | {'C': 0.1} |
| classificacao | logistica | macro_f1 | maior | 0.4995 | 0.5662 | 0.0667 | {'C': 1} | {'C': 0.1} |
| classificacao | logistica | acuracia_balanceada | maior | 0.5043 | 0.5761 | 0.0717 | {'C': 1} | {'C': 0.1} |
| classificacao | logistica | acuracia | maior | 0.5455 | 0.6061 | 0.0606 | {'C': 1} | {'C': 0.1} |
| classificacao | logistica | f1_alta | maior | 0.6512 | 0.6977 | 0.0465 | {'C': 1} | {'C': 0.1} |
| classificacao | logistica | auc_roc | maior | 0.6261 | 0.6957 | 0.0696 | {'C': 1} | {'C': 0.1} |
| classificacao | rf_classificacao | nota_cv_macro_f1 | maior | 0.5982 | 0.6453 | 0.0471 | {'max_depth': 2, 'min_samples_leaf': 5} | {'max_depth': 2, 'min_samples_leaf': 5} |
| classificacao | rf_classificacao | macro_f1 | maior | 0.5227 | 0.6330 | 0.1102 | {'max_depth': 2, 'min_samples_leaf': 5} | {'max_depth': 2, 'min_samples_leaf': 5} |
| classificacao | rf_classificacao | acuracia_balanceada | maior | 0.5261 | 0.6478 | 0.1217 | {'max_depth': 2, 'min_samples_leaf': 5} | {'max_depth': 2, 'min_samples_leaf': 5} |
| classificacao | rf_classificacao | acuracia | maior | 0.5758 | 0.6667 | 0.0909 | {'max_depth': 2, 'min_samples_leaf': 5} | {'max_depth': 2, 'min_samples_leaf': 5} |
| classificacao | rf_classificacao | f1_alta | maior | 0.6818 | 0.7442 | 0.0624 | {'max_depth': 2, 'min_samples_leaf': 5} | {'max_depth': 2, 'min_samples_leaf': 5} |
| classificacao | rf_classificacao | auc_roc | maior | 0.6696 | 0.7391 | 0.0696 | {'max_depth': 2, 'min_samples_leaf': 5} | {'max_depth': 2, 'min_samples_leaf': 5} |
| regressao | ridge | nota_cv_rmse | menor | 31.5008 | 31.2784 | -0.2223 | {'alpha': 100} | {'alpha': 100} |
| regressao | ridge | rmse | menor | 37.9301 | 32.2740 | -5.6561 | {'alpha': 100} | {'alpha': 100} |
| regressao | ridge | mae | menor | 32.3103 | 27.6930 | -4.6174 | {'alpha': 100} | {'alpha': 100} |
| regressao | rf_regressao | nota_cv_rmse | menor | 34.6335 | 34.6379 | 0.0044 | {'max_depth': 2, 'min_samples_leaf': 10} | {'max_depth': 2, 'min_samples_leaf': 10} |
| regressao | rf_regressao | rmse | menor | 38.4511 | 27.3014 | -11.1497 | {'max_depth': 2, 'min_samples_leaf': 10} | {'max_depth': 2, 'min_samples_leaf': 10} |
| regressao | rf_regressao | mae | menor | 32.4723 | 23.0006 | -9.4718 | {'max_depth': 2, 'min_samples_leaf': 10} | {'max_depth': 2, 'min_samples_leaf': 10} |

### 10.7 Previsão em lote para 2026-09 (`previsao_lote_2026-09.csv`)

| mes | janela_prevista | modelo | papel | classe_prevista | previsto | proba_alta | rotulo |
|---|---|---|---|---|---|---|---|
| 2026-09 | 2026-10 a 2027-09 | rf_classificacao | final | queda | 0 | 0.1638 | indicativa |
| 2026-09 | 2026-10 a 2027-09 | logistica | comparacao | queda | 0 | 0.0162 | indicativa |

### 10.8 Monitoramento de drift (`monitoramento_drift_2026-09.csv`)

| mes | variavel | valor | media_treino | desvio_treino | z | limite_z | alerta |
|---|---|---|---|---|---|---|---|
| 2026-09 | cambio_medio_var6m | -1.6611 | 3.7984 | 11.0224 | -0.4953 | 3 | ok |
| 2026-09 | cambio_medio_var12m | -4.1491 | 9.7460 | 16.6208 | -0.8360 | 3 | ok |
| 2026-09 | arabica_usd_kg_var6m | -1.4925 | 4.5682 | 13.6749 | -0.4432 | 3 | ok |
| 2026-09 | arabica_usd_kg_var12m | -17.7803 | 5.7713 | 20.3791 | -1.1557 | 3 | ok |
| 2026-09 | chuva_anom_l3 | 0.5756 | -0.1170 | 1.2613 | 0.5491 | 3 | ok |
| 2026-09 | chuva_anom_l6 | 0.4744 | -0.1006 | 1.2669 | 0.4538 | 3 | ok |
| 2026-09 | tempmin_anom_l3 | 0.1934 | 0.0489 | 1.3423 | 0.1077 | 3 | ok |
| 2026-09 | tempmin_anom_l6 | -0.5831 | 0.1462 | 1.3668 | -0.5336 | 3 | ok |
| 2026-09 | oni_l6 | 0.1100 | 0.2885 | 0.8982 | -0.1987 | 3 | ok |
| 2026-09 | oni_l12 | -0.4300 | 0.4140 | 0.8630 | -0.9780 | 3 | ok |
| 2026-09 | mes_sen | -1.0000 | -0.0000 | 0.7071 | -1.4142 | 3 | ok |
| 2026-09 | mes_cos | -0.0000 | -0.0000 | 0.7071 | -0.0000 | 3 | ok |
| 2026-09 | acum12_passado | -17.8015 | 6.8626 | 13.4217 | -1.8376 | 3 | ok |

## 11. Figuras geradas (`relatorio/figuras/`)

- `13_curvas_roc.png` (curvas ROC da logística e do RF)
- `14_treino_cv_teste.png` (treino, validação cruzada e teste)
- `15_erros_rf_no_tempo.png` (série real com os meses marcados como acerto, FP e FN)
- `16_arabica_vs_robusta.png` (arábica e robusta em base 100)
- `17_painel_previsao.png`, `18_painel_metricas.png`, `19_painel_drift.png` e `19_painel_drift_close.png` (capturas do painel, pelo autor)

Todas as figuras dos scripts levam a nota "resultados indicativos: teste com 33 linhas (cerca de 3 janelas independentes)".

## 12. Respostas para as seções do relatório

### 4.3 Overfitting e underfitting

- Há **overfitting forte**: a logística chega a 1,0000 de macro-F1 no treino, cai para 0,7778 na validação cruzada e para 0,4995 no teste; o RF vai de 0,9855 para 0,5982 e 0,5227. Com 72 meses (cerca de 6 anos independentes) e 13 variáveis, os modelos decoram o treino. Na regressão, o RF vai de RMSE 12,8502 (treino) a 34,6335 (validação cruzada) e 38,4511 (teste).
- Mas **não é só overfitting**: o teste é mais difícil. Os baselines, que não aprendem nada, também pioram: o RMSE da média vai de 21,9507 (treino) para 35,0413 (teste), e o macro-F1 da persistência do sinal vai de 0,6494 para 0,2993. O teste contém o maior ciclo da série (o pico de 82% em 2024-05 e a queda seguinte). A queda de desempenho mistura overfitting com mudança de regime, e o relatório precisa dizer as duas coisas.
- A conferência do diagnóstico contra `validacao_cruzada.csv` bateu nos 8 valores (por exemplo, 0,7778 na logística e 0,5982 no RF).

### 5.1 Métricas completas

- Tabela do item 10.1: acurácia, precisão, recall e F1 por classe (alta e queda), macro-F1, acurácia balanceada, matriz de confusão e AUC-ROC (só logística e RF; os baselines ficam "n/d").
- AUC-ROC: 0,6696 no RF e 0,6261 na logística. Comparando um mês que teve alta com um que teve queda, o RF dá a maior probabilidade de alta ao mês certo em cerca de 67% das vezes, contra 50% de um palpite ao acaso: capacidade de ordenação modesta mas real, indicativa por causa das 33 linhas.
- **Paradoxo da acurácia:** o RF tem acurácia menor que a do baseline de maioria (0,5758 contra 0,6970) e ainda assim é melhor nas métricas de decisão (macro-F1 0,5227 contra 0,4107), porque acerta 4 das 10 quedas e o baseline nenhuma. As métricas complementares não mudam nenhuma decisão de modelagem.

### 5.2 Robusta (dúvida do blend arábica e conilon)

- Correlação arábica e robusta: níveis 0,5266 (treino 2016 a 2021) e 0,8648 (todo o período); variação em 6 meses 0,7568 e 0,6252; variação em 12 meses 0,7037 e 0,6140. As variações andam juntas, mas não são iguais: o robusta traz informação em parte diferente do arábica. Os níveis mudam de comportamento ao longo do tempo (a alta conjunta de 2023 a 2025 aproximou os dois preços).
- Variante com 15 variáveis (as 13 mais `robusta_usd_kg_var6m` e `robusta_usd_kg_var12m`), mesmo protocolo (mesma validação cruzada, grades, pesos, semente e tolerâncias). **No teste, melhora em tudo:** RF de classificação, macro-F1 0,5227 para 0,6330 e AUC-ROC 0,6696 para 0,7391; RMSE do RF de regressão de 38,4511 para 27,3014, que fica cerca de 22% abaixo do baseline da média (35,0413), o que cumpriria a premissa de aceitação (pelo menos 10% abaixo) que a Fase B não atingiu.
- **A validação cruzada não confirma:** quase nada muda no treino de 2016 a 2021, em que arábica e robusta andavam juntos (logística 0,7778 para 0,7498; RF de classificação 0,5982 para 0,6453; RF de regressão 34,6335 para 34,6379).
- Hipótese registrada antes do resultado: "Em 2023 o robusta subiu enquanto o arábica caía; se isso aparecer nos dados, a variante pode corrigir parte dos FN de 2023-05 a 2023-12." Nos dados, o movimento oposto existe (de 2023-05 a 2023-12, a variação em 12 meses do arábica vai de -15,51% a -31,36% e volta a 0,43%, enquanto a do robusta fica entre +10,98% e +45,85%), mas só 1 dos 8 FN virou acerto (2023-12); a probabilidade de alta do RF nesse período subiu na direção certa, mas ficou abaixo de 0,5 em 7 dos 8 meses. A hipótese se confirmou em parte.
- A variante **não substitui** o modelo final nem as 13 variáveis do modelo principal: escolher a variante porque foi melhor no teste seria usar o teste para escolher modelo, o que a constituição proíbe. Ela entra como análise de sensibilidade.

### 5.3 Análise de erros

- O RF de classificação errou 14 meses (8 FN e 6 FP); a logística errou 15. Como as janelas de 12 meses se sobrepõem, os meses errados não são independentes: são dois episódios.
  - 2023-05 a 2023-12: o modelo previu queda e veio a alta de 2024 (FN, variação real de até +39,6%).
  - 2025-04 a 2025-09: o modelo previu alta e veio a queda de 2026 (FP, variação real de até -17,8%).
- O modelo segue a tendência do arábica e erra justamente nas viradas, que é quando a previsão seria mais valiosa.
- Ligação com a família: o bloco de 2025 é o erro mais caro para o produtor (segurar a safra esperando alta). O uso conservador, tratar "alta" como confirmação e não como ordem de segurar, protegeria exatamente nesse período.

### 6.1 Implantação

- Previsão em lote (`python src/16_prever_lote.py [AAAA-MM]`): usa o RF de classificação final e grava classe prevista e probabilidade de alta, mais a previsão da logística para comparação, sempre marcadas como indicativas. Para 2026-09 (janela 2026-10 a 2027-09): RF **queda** (0,1638 de probabilidade de alta) e logística **queda** (0,0162).
- Painel Streamlit só de leitura (`streamlit run app/painel.py`) com previsão do último mês, métricas completas, matriz de confusão, importância das variáveis, alertas de drift e limitações.
- O script 11 (previsão ilustrativa de 2026-09) continua como estava; o autor aprovou seu uso como demonstração da implantação em 2026-11-28.

### 6.4 Monitoramento e próxima versão

- Controle de drift: z-score de cada uma das 13 variáveis do mês em relação à média e ao desvio do treino, com alerta quando |z| > 3. Em 2026-09 não há alertas (maior |z| = 1,84, em `acum12_passado`).
- A variante com robusta é a **primeira candidata para a próxima versão**, a ser confirmada com dados novos (a validação cruzada não a confirmou).
- Quando saírem os dados de 2026-10 em diante, refazer a previsão em lote.

### 6.5 Conclusão pessoal (leitura do autor)

O resultado da variante com robusta, ainda que só indicativo, sugere que a conclusão pode mudar de "preço internacional do arábica" para "preço internacional do café, arábica e robusta": há indício de que o robusta, próximo do conilon do blend, pesa no preço ao consumidor quando se afasta do arábica. A confirmação depende de dados novos.

## 13. Decisões, desvios e limitações da Fase C (de `docs/registro-de-correcoes.md`)

| Data | Script | Erro | Causa | Correção |
|---|---|---|---|---|
| 2026-11-28 | constituição (v1.1.0 -> v1.2.0) | Emenda MINOR aprovada pelo autor para a Fase C | O relatório final exige acurácia, precisão, recall, F1 e AUC-ROC; o modelo final foi escolhido depois do teste; há análise de sensibilidade com o robusta; a Fase C usa os dados já baixados e precisa de streamlit e pytest | Acrescentados, sem remover nada: no Princípio III (métricas complementares, uso do teste, modelo final `rf_classificacao`, análise de sensibilidade) e em Additional Constraints (dados, dependências). Versão 1.2.0, emenda em 2026-11-28. Esclarecimento na mesma emenda: no Princípio III, a frase "O teste MUST ser usado uma única vez, ao final" ganhou "para decisões de modelagem; leituras adicionais seguem o parágrafo 'Uso do teste' (v1.2.0)", sem remover texto. Nenhum código alterado |
| 2026-11-28 | docs/pacote-de-retorno-faseb.md (processo) | Título da seção 5.7 dizia "aprovada pelo autor" sem data | O script 11 (previsão ilustrativa de 2026-09) passou a ser usado como demonstração da implantação, com aprovação do autor em 2026-11-28 | Título corrigido para "uso como demonstração da implantação aprovado pelo autor em 2026-11-28". Script 11 e resultados inalterados |
| 2026-11-28 | dependências (streamlit e pytest) | Aprovação do autor cobre as dependências indiretas do streamlit | O `streamlit` traz dependências indiretas (altair, pyarrow, pydeck, protobuf, uvicorn e outras) que a constituição v1.2.0 não lista; apontado pela análise de consistência da Fase C (R1) | Aprovação do `streamlit` entendida como cobrindo as dependências indiretas, listadas no `requirements-lock.txt` (gerado no T011). Nenhuma outra dependência nova. Nenhum código alterado |
| 2026-11-28 | specs/002-fase-c-implantacao-robusta (spec, plano e tarefas) | Ajustes após a análise de consistência (`/speckit.analyze`) | Reprodução "do zero" exigiria recoletar (scripts 01 a 04), o que a Fase C proíbe; mensagens de arquivo ausente mandavam rodar a coleta; ressalva da acurácia simples sem tarefa; spec e plano com contagens divergentes (8 linhas contra 20; 3 contra 4 arquivos de teste) | SC-011 e teste independente da US8 reescritos (a partir do snapshot de `dados/brutos/`, scripts 05 em diante reproduzem as tabelas byte a byte; recoleta reproduz o método, não os números); seção "Reprodução" no README; três formatos de mensagem de arquivo ausente (01 a 04: restaurar o snapshot; `arabica.csv` e `robusta.csv`: script 05; `dados/processados/`: script NN); script 12 imprime a ressalva da acurácia simples; aba Limitações com 5 itens mínimos; demais ajustes de redação. Nenhum código alterado |
| 2026-11-28 | src/05_ler_arabica.py, src/06_montar_dataset.py, src/config.py (T003); relatorio/tabelas/valores_ausentes.csv | Robusta acrescentado aos dados; o plano dizia que o script 07 não era afetado | O 07 lista todas as colunas do dataset em `valores_ausentes.csv`, por isso ganhou 4 linhas do robusta (0 ausentes). Nenhuma linha antiga mudou; as outras 13 tabelas e as figuras estão idênticas | 05 grava também `robusta.csv` (coluna "Coffee, Robusta" da mesma planilha local, 141 meses, sem download); 06 junta o robusta e cria `robusta_usd_kg_var3m/6m/12m`; `FEATURES_MODELO_ROBUSTA` em `config.py`. `arabica.csv` com hash idêntico e as 49 colunas antigas do `dataset_mensal.csv` idênticas à cópia de segurança. Critério daqui em diante: as 13 tabelas da Fase B ficam byte a byte iguais; `valores_ausentes.csv` passa a ter a versão do T003; tabelas novas são acréscimos |
| 2026-11-28 | specs/002-fase-c-implantacao-robusta (T007, análise de sensibilidade com robusta) | Hipótese registrada antes de rodar a variante com robusta | Pelo conhecimento de mercado do autor, em 2023 o robusta subiu (oferta apertada no Vietnã e na Indonésia) enquanto o arábica caía em relação a 2022; registrar a hipótese antes do resultado fortalece a conclusão, qualquer que seja ela | Hipótese: "Em 2023 o robusta subiu enquanto o arábica caía; se isso aparecer nos dados, a variante pode corrigir parte dos FN de 2023-05 a 2023-12." O resultado será relatado como sair, e a variante não substitui o modelo final nem as 13 variáveis do modelo principal |
| 2026-11-28 | docs/registro-de-correcoes.md e src/config.py (processo) | Acentos viraram "?" nas linhas do T003 do registro e nos comentários do T004 em `config.py` | Texto com acentos enviado ao Python por pipe do PowerShell sem codificação UTF-8 (cp1252 na entrada); apontado na conferência do T007 | Linhas e comentários regravados em UTF-8 (`PYTHONUTF8=1`); nenhum valor, código ou resultado mudou. A partir daqui, scripts com acentos são gravados com a ferramenta de arquivos ou com `PYTHONUTF8=1` e `$OutputEncoding` em UTF-8 |
| 2026-11-28 | app/painel.py (T009, gráficos) | O painel usa o `altair` diretamente (gráfico da série com eixo y que mostra valores negativos e linha de zero; barras horizontais da importância) | O `st.line_chart` escondia a variação em 12 meses abaixo de zero (a queda de 2026, −17,8%, e os vales de 2018 e 2023); o `altair` já vem instalado com o `streamlit` | Nenhuma instalação nova e nenhuma dependência nova além das já aprovadas; o `altair` entra no `requirements-lock.txt` como dependência indireta do `streamlit` |
| 2026-11-28 | relatorio/figuras (T009, capturas do painel) | Captura extra `19_painel_drift_close.png`, ao lado da `19_painel_drift.png` | Detalhe com as 13 linhas da tabela de drift, que no painel exige rolagem | Capturas feitas pelo autor; spec, plano, contratos, modelo de dados, quickstart e tarefas atualizados. O `docs/prompt_copilot_faseC.md` não foi alterado (registro histórico das instruções) |
| 2026-11-28 | specs/002-fase-c-implantacao-robusta (T010 e T011, fechamento da Fase C) | Fase C concluída: 53 testes pytest, README, LICENSE, `requirements-lock.txt` e `docs/pacote-de-retorno-faseC.md` | Os testes recalculam as métricas do modelo final `rf_classificacao` e dos outros 7 modelos com os modelos salvos (sem retreinar) e conferem divisão temporal, ausência de vazamento e as três mensagens de arquivo ausente; `METRICAS_ESPERADAS_FASE_B` entrou no `config.py` | Reprodução final: scripts 05 a 16 rodados a partir do snapshot de `dados/brutos/` deixaram os 56 arquivos de `dados/` e `relatorio/` com hash idêntico e `git status --short relatorio` vazio; nenhum teste toca em arquivo real de `dados/` (as mensagens são testadas com `tmp_path` e `monkeypatch`) |

Limitações:

1. Teste de 33 linhas (cerca de 3 janelas independentes); resultados indicativos.
2. O RF foi escolhido depois do teste; a validação cruzada favoreceu a logística (0,7778 contra 0,5982).
3. O modelo principal usa só o arábica; o café moído vendido no Brasil é em geral um blend de arábica e conilon, e o robusta só aparece na análise de sensibilidade.
4. Mudança de regime no teste (pico de 82% em 2024-05 e a queda seguinte), misturada com overfitting.
5. Dados até 2026-09; previsões para 2026-10 em diante dependem de dados novos.
6. Dados não recoletados na Fase C: números comparáveis ao relatório parcial.

## 14. Commits da Fase C

- `2b9fc06` docs: amend constitution to v1.2.0 for phase C
- `ae0bb4c` docs: fix approval date of illustrative forecast in phase B report
- `7cb16dd` docs: add phase C spec, plan and tasks
- `7b35bf8` docs: align phase C spec, plan and tasks with analysis
- `2d90ba6` docs: define data snapshot and fix commit count in phase C tasks
- `3cf3919` chore: add streamlit and pytest dependencies
- `fb20e12` feat: add robusta series to raw data and monthly dataset
- `d96313d` feat: add complete classification metrics and ROC curves
- `e551118` feat: add train, cross-validation and test overfitting diagnosis
- `808e83e` feat: add error analysis of the final random forest
- `f7efea0` docs: record robusta hypothesis for sensitivity analysis
- `af53a38` fix: restore accents lost in config comments and registry
- `128dd25` feat: add robusta sensitivity analysis
- `7c92c76` refactor: move accuracy caveat to config
- `238ad17` feat: add batch forecast and drift monitoring
- `00641ac` feat: add read-only Streamlit dashboard
- `4f0bab0` docs: add dashboard screenshots
- `56d109d` test: add pytest suite for split, leakage and metric reproduction
- `7a6b7c6` docs: update README and add MIT license
- `b84e27b` chore: add pinned requirements lock

## 15. Versões das bibliotecas

| Biblioteca | Versão |
|---|---|
| Python | 3.12.2 |
| pandas | 3.0.6 |
| numpy | 2.5.3 |
| scikit-learn | 1.9.1 |
| matplotlib | 3.11.2 |
| streamlit | 1.67.0 |
| pytest | 9.2.0 |

As versões exatas de todas as bibliotecas (inclusive as dependências indiretas do `streamlit`) estão em `requirements-lock.txt`, gerado com `pip freeze`; as versões das bibliotecas da Fase B não mudaram.

## 16. Dúvidas pendentes (para o outro chat)

1. **Variante com robusta:** como apresentar um ganho no teste que a validação cruzada não confirma? Sugestão: análise de sensibilidade, com a conclusão pessoal (6.5) marcada como indício.
2. **Escolha do RF depois do teste:** como descrever, na seção do modelo final, que a validação cruzada favoreceu a logística?
3. **Mudança de regime:** vale discutir o pico de 2024-05 e a queda seguinte como viés temporal do teste (seções 4.3 e 5.3)?
4. **Previsão de 2026-10 em diante:** refazer o script 16 quando saírem os dados de câmbio, arábica e IPCA desses meses.
