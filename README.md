# Projeto café: previsão da variação do IPCA do café moído em 12 meses (CRISP-DM, etapas 1 a 6)

O projeto prevê se a variação acumulada do IPCA do café moído nos 12 meses seguintes será de alta ou de queda (classificação), e também o valor da variação (regressão). Fase A: coleta e EDA (scripts 01 a 07). Fase B: modelagem e avaliação (scripts 08 a 11). Fase C: métricas completas, diagnóstico de overfitting, análise de erros, variante com o preço do robusta, previsão em lote, painel e testes (scripts 12 a 16, `app/`, `tests/`).

Scripts simples, executados um por vez, na ordem. Cada um gera arquivos que o próximo usa.
Os resultados reais da execução preenchem as seções do relatório.

**Modelo final para implantação:** Random Forest de classificação (`rf_classificacao`), escolhido pelo autor em 2026-11-28, **depois** da avaliação no teste. A validação cruzada favoreceu a regressão logística (macro-F1 agrupado 0,7778 contra 0,5982). O teste tem 33 linhas (cerca de 3 janelas independentes de 12 meses): todos os resultados são indicativos. A acurácia simples engana no teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda.

## Passo 1: preparar o ambiente no PyCharm (uma vez)

1. Abra a pasta `cafe-ml` no PyCharm (File > Open).
2. Crie um ambiente virtual com Python 3.12 (Settings > Project > Python Interpreter > Add Interpreter > Virtualenv).
3. No terminal do PyCharm: `pip install -r requirements.txt` (para rodar também os testes: `pip install -r requirements-dev.txt`). O arquivo `requirements-lock.txt` guarda as versões exatas do ambiente do autor (`pip freeze`); para reproduzir o ambiente, use `pip install -r requirements-lock.txt`.
4. Rode os scripts sempre a partir da pasta raiz `cafe-ml`, por exemplo: `python src/01_coletar_ipca.py`

`streamlit` é usado só no painel (`app/`) e `pytest` só nos testes (`requirements-dev.txt`); não há outra dependência.

## Passo 2: gerar os links do IPCA no SIDRA (manual, 1 vez)

Não coloquei códigos de tabela e de categoria no código de propósito: confirme tudo você mesmo no SIDRA.

1. Acesse sidra.ibge.gov.br e abra a tabela 7060 (IPCA, de 2020 em diante).
2. Selecione: variável = variação mensal; categoria = o subitem **café moído**; território = Brasil; período = todos os meses.
3. Na tela de consulta, use a opção que gera o **link da API** e copie o endereço.
4. Repita para o período anterior (2015 a 2019): procure no SIDRA a tabela do IPCA que cubra esses anos, com o mesmo subitem e a mesma variável. Confirme o código dela e o período de cobertura.
5. Cole os dois links em `URLS_IPCA_CAFE` no arquivo `src/config.py`.
6. Os links devem cobrir **desde 2015** (precisamos de 1 ano extra para as defasagens).

## Passo 3: baixar a planilha do Banco Mundial (manual, 1 vez)

Em worldbank.org/en/research/commodity-markets, baixe a planilha mensal de preços (Pink Sheet, arquivo Excel) e salve em `dados/brutos/`.

## Passo 4 (opcional): dados de safra da CONAB

Crie `dados/brutos/safra_conab.csv` com as colunas `ano,producao_milhoes_sacas,bienalidade` (valor "positiva" ou "negativa"), preenchido a partir das publicações da CONAB (Acompanhamento da Safra Brasileira de Café), de 2015 em diante. Sem esse arquivo, o projeto roda sem as variáveis de safra.

## Ordem de execução

| Ordem | Script | O que faz | Seção do relatório |
|---|---|---|---|
| 1 | `01_coletar_ipca.py` | Baixa o IPCA do café moído e checa meses faltando | 9, 10, 12 |
| 2 | `02_coletar_cambio.py` | Baixa o câmbio mensal do Banco Central | 9, 10 |
| 3 | `03_coletar_clima.py` | Baixa chuva e temperatura mínima (NASA POWER) | 9, 10 |
| 4 | `04_coletar_oni.py` | Baixa o índice ENSO (NOAA) | 9, 10 |
| 5 | `05_ler_arabica.py` | Lê o arábica do Banco Mundial | 9, 10 |
| 6 | `06_montar_dataset.py` | Junta tudo, cria defasagens, anomalias e o alvo | 10, 11, 17 |
| 7 | `07_eda.py` | Estatísticas, ausentes, outliers, correlações, 8 gráficos | 12 a 16 |
| 8 | `08_preparar_modelagem.py` | Divisão temporal: treino 72 linhas (2016-01 a 2021-12), teste 33 linhas (2023-01 a 2025-09), 2022 descartado | Fase B |
| 9 | `09_treinar_modelos.py` | Validação cruzada temporal, escolha das configurações e treino dos modelos (o teste fica fechado) | Fase B |
| 10 | `10_avaliar_modelos.py` | Avalia os modelos no teste (macro-F1, acurácia balanceada, RMSE) | Fase B |
| 11 | `11_prever_ilustrativo.py` | Previsão ilustrativa de 2026-09 (demonstração da implantação) | Fase B |
| 12 | `12_metricas_completas.py` | Acurácia, precisão, recall, F1, AUC-ROC e matriz de confusão dos 4 modelos de classificação; curvas ROC | 5.1 |
| 13 | `13_diagnostico_overfitting.py` | Métrica no treino, na validação cruzada e no teste dos 8 modelos | 4.3 |
| 14 | `14_analise_erros.py` | Meses em que o RF de classificação errou (VP, VN, FP, FN), por ano e por tipo | 5.3 |
| 15 | `15_sensibilidade_robusta.py` | Correlação arábica e robusta; variante com o robusta, lado a lado com a base | 5.2 e 6.5 |
| 16 | `16_prever_lote.py [AAAA-MM]` | Previsão do mês (padrão: o último com as 13 variáveis) e controle de drift | 6.1 e 6.4 |

Saídas: `dados/brutos/` (dados coletados), `dados/processados/` (dataset, treino, teste e modelos salvos), `relatorio/tabelas/` (CSVs para o relatório) e `relatorio/figuras/` (gráficos PNG; as figuras 17 a 19 são capturas do painel, tiradas pelo autor).

Observações:

- O script 05 também grava `robusta.csv` (coluna "Coffee, Robusta" da mesma planilha local) e o 06 cria `robusta_usd_kg` e as variações `var3m`, `var6m` e `var12m`. O robusta só entra na variante de sensibilidade (script 15); o modelo principal continua com as mesmas 13 variáveis.
- O script 15 só chama funções auxiliares do 09 e grava apenas arquivos com sufixo `_robusta`; ele confere que `validacao_cruzada.csv`, `hiperparametros_escolhidos.csv` e `modelos_treinados.joblib` não mudaram.
- A Fase C **não recoleta dados das APIs**: usa os arquivos já presentes em `dados/brutos/` (retrato até 2026-09), para manter os números comparáveis ao relatório parcial.

## Painel de implantação

```
streamlit run app/painel.py
```

Painel só de leitura (não treina nada), com quatro abas: Previsão (série do IPCA do café moído e previsão do último mês, marcada como indicativa), Métricas e variáveis (tabela completa, matriz de confusão e importância das variáveis do RF), Drift (alertas de mudança nos dados) e Limitações. Ele lê as tabelas geradas pelos scripts e o `modelos_treinados.joblib`; se faltar um arquivo, mostra qual script rodar.

## Testes

```
python -m pytest
```

Os testes (`tests/`) só leem os dados e conferem: a divisão temporal (72 e 33 linhas, intervalo de 12 meses, sem sobreposição de datas), a ausência de vazamento (ONI com defasagem mínima de 2 meses; nenhuma variável do modelo com dado posterior ao mês), a reprodução das métricas da Fase B com tolerância de 1e-4 e as mensagens de arquivo ausente. Quando falta um arquivo de `dados/`, o teste falha dizendo qual script rodar. Nenhum teste move, renomeia ou apaga arquivos de `dados/`.

## Reprodução

**Snapshot de dados:** cópia da pasta `dados/brutos/` de 2026-11-28, guardada pelo autor fora do repositório. A pasta `dados/` não está no Git.

Há duas situações:

1. **A partir do snapshot preservado** de `dados/brutos/`, executar os scripts 05 em diante (`python src/05_ler_arabica.py`, e assim até o 16) reproduz as tabelas de `relatorio/tabelas/` byte a byte. A prova é `git status --short relatorio` vazio depois da execução.
2. **Seguindo o README do zero**, com recoleta pelos scripts 01 a 04, o método é reproduzido, mas os números podem diferir, porque as fontes trazem meses novos e podem revisar valores.

Se faltar um arquivo coletado pelos scripts 01 a 04, restaure o snapshot em vez de recoletar: recoletar traria meses novos e mudaria os números do relatório.

## Fase D

A Fase D acrescenta levantamentos da Conab, clima público da Bahia, alertas conservadores e uma aba de contexto regional. A produção usa a variante **R**, com 15 variáveis: as 13 da Fase B e as variações de 6 e 12 meses do preço do robusta. Os blocos da Conab e do clima da Bahia foram avaliados, mas não entraram no modelo segundo a regra pré-registrada.

Com o snapshot da Fase D em `dados/brutos/` e os artefatos das fases anteriores disponíveis, execute na raiz:

```powershell
python src/17_conab_levantamentos.py --offline
python src/18_clima_bahia.py --offline
python src/19_dataset_faseD.py
python src/20_eda_faseD.py
python src/21_avaliar_blocos.py
python src/22_prever_producao.py
```

O `17` valida os levantamentos e as cópias locais dos boletins; o `18` processa NASA POWER e INMET; o `19` monta o dataset da Fase D; o `20` produz a análise exploratória; o `21` compara os blocos e grava o modelo; e o `22` gera a previsão, os alertas e o contexto. Os dois primeiros usam `--offline` para não baixar dados. O `22` aceita um mês opcional `AAAA-MM` e, sem argumento, usa o último mês com todas as variáveis de produção. A atualização opcional da US7 não foi implementada.

O painel é aberto com `streamlit run app/painel.py` e tem cinco abas: Previsão, Métricas e variáveis, Drift, Contexto da família produtora e Limitações. O contexto usa apenas dados públicos regionais de Dom Basílio e Piatã e da Conab, sem dados da propriedade. Os alertas cobrem drift (A1), sinal fraco (A2), divergência entre modelos (A3), dados defasados (A4) e chuva baixa (A5); uma janela de chuva incompleta não é preenchida.

O teste tem 33 linhas, cerca de três janelas independentes; a escolha do modelo com robusta ocorreu depois de conhecido o teste, portanto suas métricas são leituras não independentes. As previsões são indicativas, não recomendações. O painel lê as informações do modelo de produção em `relatorio/tabelas/modelo_producao_resumo_faseD.csv`; os modelos serializados permanecem fora do Git. O pré-registro, as fontes, os resultados e as limitações estão em `docs/preregistro-faseD.md`, `docs/mapa-fontes-conab.md` e `docs/pacote-de-retorno-faseD.md`.

Author: db.mars@proton.me