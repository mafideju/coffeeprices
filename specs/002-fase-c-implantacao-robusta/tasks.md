---
description: "Tarefas da Fase C do cafe-ml: reprodução da Fase B, métricas completas, diagnóstico, análise de erros, variante com robusta, previsão em lote, painel, testes e documentação"
---

# Tarefas: Fase C — métricas completas, robusta, implantação e monitoramento

**Entrada**: `specs/002-fase-c-implantacao-robusta/` (`spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `contracts/interfaces.md`)
**Pré-requisito**: Fases A e B concluídas; constituição v1.2.0 (emenda aplicada).
**Ordem**: sequencial T001 → T011, definida pelo autor. As 🛑 PARADAS são pontos de revisão: a tarefa seguinte só começa com o "pode seguir" do autor.
**Formato**: `- [ ] Txxx [USn] descrição com caminho exato`. As tarefas são do tamanho de um commit; os comandos rodam da raiz do repositório.

## Regras para todas as tarefas

1. **Nunca inventar dados.** Todo número do relatório vem de arquivo existente ou de cálculo sobre ele. Resultado ruim ou nulo é reportado como está (inclusive a variante com robusta).
2. **Reprodução primeiro.** Nenhum script novo roda antes de o T002 ser aprovado. Qualquer diferença da Fase B: parar e mostrar ao autor.
3. **Nenhum modelo da Fase B é retreinado com mudança de configuração.** O teste só é lido para métricas complementares, diagnóstico de overfitting e análise de erros dos modelos congelados (constituição, Princípio III, "Uso do teste").
4. **Sem recoleta.** Os scripts 01 a 04 NÃO são rodados. O único dado novo é a coluna "Coffee, Robusta" da planilha Pink Sheet já baixada (via 05).
5. **Nenhum passo move, renomeia ou apaga arquivos reais de `dados/`.** A pasta não está no Git. Backup fora do repositório: `..\backup_dados_2026-11-28.zip`. Testes de arquivo ausente usam `tmp_path` e `monkeypatch`.
6. **Configuração só em `src/config.py`.** Scripts simples e numerados, sem classes nem camadas extras. Só `streamlit` (painel, pasta `app/`) e `pytest` (`requirements-dev.txt`) são dependências novas.
7. **Comando padrão**: `$env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe src\NN_nome.py`. Sem `PYTHONIOENCODING`, os acentos quebram no console do Windows.
8. **PowerShell**: crase + `r` dentro de aspas duplas vira quebra de linha. Para texto com crases (nomes entre crases em Markdown), use a ferramenta de edição ou aspas simples. Gravar arquivos em UTF-8 sem BOM e ler com `-Encoding UTF8`.
9. **Commits**: um por tarefa (Conventional Commits, descrição em inglês, trailer `Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>`). Só com aprovação do autor. Nas tarefas sem PARADA, o commit é proposto junto com o resumo e feito quando o autor aprovar, em ordem. Nunca `git add -A`; adicionar só os arquivos listados na tarefa.
10. **Registro**: toda alteração em script existente ou decisão nova ganha linha em `docs/registro-de-correcoes.md` (Princípio V).
11. **Figuras e tabelas**: tabelas em `relatorio/tabelas/`, figuras numeradas a partir de `13_` em `relatorio/figuras/`, sempre pelos scripts. Só as figuras 17, 18 e 19 (capturas do painel) são do autor.

## Pré-condição (antes do T001)

Cinco commits de documentação, com a árvore limpa no fim. Os três primeiros foram autorizados pelo autor, nesta ordem (já feitos: `2b9fc06`, `ae0bb4c` e `7cb16dd`); o quarto, `docs: align phase C spec, plan and tasks with analysis` (`7b35bf8`), traz os ajustes da análise; o quinto, `docs: define data snapshot and fix commit count in phase C tasks`, fecha os achados L1 e L2. Os três autorizados:

1. `docs: amend constitution to v1.2.0 for phase C` (`.specify/memory/constitution.md` + a linha da emenda em `docs/registro-de-correcoes.md`)
2. `docs: fix approval date of illustrative forecast in phase B report` (`docs/pacote-de-retorno-faseb.md` + a linha correspondente do registro)
3. `docs: add phase C spec, plan and tasks` (`specs/002-fase-c-implantacao-robusta/`; o `.specify/feature.json` está no `.gitignore` de `.specify` e fica de fora)

O registro tinha as duas primeiras linhas no mesmo arquivo; elas foram separadas com `git update-index` e conferidas com `git show`. A árvore limpa é necessária para a prova pelo Git do T002.

---

## T001 — Constituição v1.2.0 conferida e dependências instaladas

- [X] T001 Conferir a emenda da constituição, o ponto de partida e instalar `streamlit` e `pytest`
  - **Conferir**: `Select-String -Path .specify\memory\constitution.md -Pattern 'Version\*\*: 1.2.0','Last Amended\*\*: 2026-11-28'`; o Sync Impact Report lista 1.0.0 → 1.1.0 → 1.2.0; `rf_classificacao` aparece inteiro e numa linha só (`Get-Content docs\registro-de-correcoes.md -Tail 3`).
  - **Conferir o ponto de partida**: `git --no-pager status --short` vazio; `git --no-pager log --oneline -6` mostra os cinco commits de documentação (`2b9fc06`, `ae0bb4c`, `7cb16dd`, `7b35bf8` e o da definição do snapshot); `Test-Path ..\backup_dados_2026-11-28.zip` é `True`; `dados\` tem os 11 arquivos de sempre.
  - **Instalar**: guardar `pip list` (numpy, pandas, scikit-learn, matplotlib, openpyxl, requests, joblib); `.\.venv\Scripts\python.exe -m pip install streamlit pytest`; comparar de novo as versões e rodar `pip check`.
  - **Arquivos**: `requirements.txt` (acrescentar `streamlit`); `requirements-dev.txt` novo com `-r requirements.txt` e `pytest`. O `requirements-lock.txt` fica para o T011.
  - **Esperado**: versão 1.2.0; nenhuma versão das bibliotecas da Fase B muda; as dependências indiretas novas do `streamlit` são só as previstas em `research.md` (a aprovação do autor cobre essas indiretas, registrada em `docs/registro-de-correcoes.md`; a lista completa aparece no `requirements-lock.txt`, no T011); `pip check` sem conflito (se houver conflito: parar e mostrar). Nenhum arquivo de `relatorio/` muda.
  - **Commit**: `chore: add streamlit and pytest dependencies` (`requirements.txt`, `requirements-dev.txt`)

---

## T002 — Reprodução da Fase B (RF-01) [US1]

**Objetivo**: provar que rodar 06, 08, 09 e 10 com os dados existentes reproduz a Fase B. É a MVP: sem ela nada continua.

- [X] T002 [US1] Rodar 06, 08, 09 e 10 sem alterá-los e comparar com a Fase B
  - **Antes**: salvar o SHA-256 (`Get-FileHash`) de `dados\processados\*.csv`, de `relatorio\tabelas\*.csv` e de `dados\brutos\arabica.csv` em arquivo fora do repositório (por exemplo `$env:TEMP\hashes_faseB_antes.csv`). Os `.joblib` não entram no hash.
  - **Comando** (nesta ordem): `$env:PYTHONIOENCODING='utf-8'; foreach ($s in '06_montar_dataset','08_preparar_modelagem','09_treinar_modelos','10_avaliar_modelos') { .\.venv\Scripts\python.exe "src\$s.py"; if ($LASTEXITCODE -ne 0) { break } }`
  - **Depois**: salvar os hashes de novo e comparar. Em seguida, `git --no-pager status --short relatorio`.
  - **Esperado, métricas** (tolerância 1e-4, lidas de `relatorio\tabelas\metricas_*.csv`):
    - macro-F1: 0,4107 (maioria), 0,2993 (persistência do sinal), 0,4995 (logística), 0,5227 (RF);
    - acurácia balanceada: 0,5000, 0,2891, 0,5043, 0,5261;
    - RMSE: 35,0413 (média), 55,8725 (persistência), 37,9301 (Ridge), 38,4511 (RF regressão).
  - **Esperado, prova pelo Git**: nenhum arquivo de `relatorio/tabelas/` aparece no `git status`. Se aparecer figura `.png`, abrir e comparar com a versão anterior (diferença interna do arquivo sem mudança visual não é problema). Hashes de `dados\processados\*.csv` idênticos.
  - **Se algo divergir**: parar, não rodar mais nada e mostrar ao autor.
  - **Commit**: nenhum (só verificação; a árvore deve continuar limpa).
  - 🛑 **PARADA**: mostrar a comparação das métricas, os hashes e o `git status`. O T003 só começa com a aprovação.

---

## T003 — Robusta nos dados (RF-05) [US5]

**Objetivo**: ler "Coffee, Robusta" da planilha já baixada e acrescentar `robusta_usd_kg` e as variações ao dataset, sem alterar nada do que existia.

- [X] T003 [US5] Alterar `src/05_ler_arabica.py`, `src/06_montar_dataset.py` e `src/config.py` (mudanças mínimas)
  - **Cópia de segurança antes de mexer**: `Copy-Item dados\processados\dataset_mensal.csv dados\processados\dataset_mensal_faseB_backup.csv` (copiar, nunca mover); guardar o hash de `dados\brutos\arabica.csv`. A cópia fica ao lado do original; nenhum arquivo é apagado.
  - **`config.py`**: acrescentar `FEATURES_MODELO_ROBUSTA = FEATURES_MODELO + ["robusta_usd_kg_var6m", "robusta_usd_kg_var12m"]`.
  - **`05_ler_arabica.py`**: função de leitura por coluna da aba "Monthly Prices"; continua gravando `arabica.csv` e passa a gravar também `dados\brutos\robusta.csv` (colunas `mes`, `robusta_usd_kg`; sem novo download).
  - **`06_montar_dataset.py`**: juntar `robusta.csv` e criar `robusta_usd_kg_var3m`, `_var6m` e `_var12m` pelo mesmo laço das variações do arábica. Nada do que já existia muda.
  - **Comando**: `05_ler_arabica.py`, depois `06_montar_dataset.py`.
  - **Comparações** (script inline, sem gravar arquivo): `arabica.csv` com hash idêntico ao anterior; `robusta.csv` com 141 meses (2015-01 a 2026-09), sem ausentes; `dataset_mensal.csv` com 129 linhas e 53 colunas; as 49 colunas antigas idênticas à cópia, comparadas como texto (`dtype=str`), linha a linha.
  - **Reconferir a Fase B**: rodar de novo `08`, `09` e `10` (e `07`) e confirmar hashes de `dados\processados\modelagem_*.csv` iguais aos do T002 e `git --no-pager status --short relatorio` sem nenhuma tabela. As variáveis novas NÃO entram nos modelos da Fase B.
  - **Imprimir as correlações** arábica × robusta (níveis, `var6m` e `var12m`) no treino (2016-01 a 2021-12) e em todo o período, com `pandas` em um script inline que não grava nada. A tabela oficial sai no T007.
  - **Registro**: linha em `docs\registro-de-correcoes.md` (05 e 06 alterados para acrescentar o robusta; `arabica.csv` e as 49 colunas idênticas).
  - **Esperado**: tudo igual à cópia, 4 colunas novas, correlações impressas. Qualquer divergência: parar.
  - **Commit**: `feat: add robusta series to raw data and monthly dataset` (`src/config.py`, `src/05_ler_arabica.py`, `src/06_montar_dataset.py`, `docs/registro-de-correcoes.md`)
  - 🛑 **PARADA**: mostrar o resultado das comparações e as correlações.

---

## T004 — Métricas completas (RF-02) [US2]

**Objetivo**: a tabela de métricas do modelo oficial (seção 5.1) para os 4 modelos de classificação.

- [X] T004 [US2] Criar `src/12_metricas_completas.py` e as constantes de `src/config.py`
  - **`config.py`**: `MODELO_FINAL = "rf_classificacao"`, `MODELO_COMPARACAO = "logistica"`, `AVISO_TESTE`, `ACURACIA_E_F1_ESPERADOS` e `TOLERANCIA_REPRODUCAO = 1e-4`.
  - **Script 12**: lê `modelos_treinados.joblib` e `modelagem_teste.csv`; confere `classes_ == [0, 1]`; usa `predict_proba` (coluna da classe 1) na logística e no RF. Não treina nada.
  - **Saídas**: `relatorio\tabelas\metricas_classificacao_completas.csv` (4 modelos: acurácia, precisão, recall e F1 por classe — alta e queda —, macro-F1, acurácia balanceada, VN, FP, FN, VP e AUC-ROC; baselines com "n/d"; `zero_division=0`), `relatorio\tabelas\previsoes_teste_proba.csv` e `relatorio\figuras\13_curvas_roc.png` (logística e RF).
  - **Esperado**:
    - acurácia 0,6970 (maioria), 0,3636 (persistência), 0,5455 (logística), 0,5758 (RF);
    - F1 da classe alta 0,8214, 0,5116, 0,6512, 0,6818;
    - macro-F1 e acurácia balanceada iguais ao T002; matriz do RF: VN 4, FP 6, FN 8, VP 15; AUC-ROC só para logística e RF.
  - **Conferência**: o script confere as matrizes de confusão com `metricas_classificacao.csv` da Fase B e para com erro se divergirem.
  - **Ressalva impressa (constituição, Princípio III)**: o script imprime, junto da tabela: "A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda." e a nota de que as métricas complementares não mudam nenhuma decisão de modelagem. A mesma frase entra no painel (aba Métricas e variáveis) e no pacote do T011.
  - **Commit**: `feat: add complete classification metrics and ROC curves` (`src/config.py`, `src/12_metricas_completas.py`, as duas tabelas e a figura 13)
  - 🛑 **PARADA**: mostrar a tabela completa e a figura 13.

---

## T005 — Diagnóstico de overfitting (RF-03) [US3]

- [X] T005 [US3] Criar `src/13_diagnostico_overfitting.py`
  - **Script 13**: para os 8 modelos, métrica no treino (modelo ajustado nas 72 linhas, previsão nas mesmas 72), na validação cruzada e no teste. Classificação: macro-F1, acurácia balanceada e acurácia. Regressão: RMSE e MAE. Coluna `diferenca_treino_menos_teste` e coluna `melhor`.
  - **Validação cruzada**: refazer as previsões agrupadas das 3 dobras, com a configuração escolhida de `hiperparametros_escolhidos.csv`, usando as funções do `09` (nunca o `main()`).
  - **Conferência (condição C2)**: macro-F1 e RMSE recalculados MUST bater com `validacao_cruzada.csv` (por exemplo 0,7778 na logística e 0,5982 no RF). Se não baterem, o script para sem gravar nada, e a tarefa é interrompida para o autor.
  - **Saídas**: `relatorio\tabelas\diagnostico_treino_cv_teste.csv` (tabela longa, 20 linhas) e `relatorio\figuras\14_treino_cv_teste.png`.
  - **Esperado**: macro-F1 do teste igual ao T002; o resultado é lido como está (a diferença entre validação cruzada e teste é achado do relatório, não defeito do script).
  - **Commit**: `feat: add train, cross-validation and test overfitting diagnosis` (script, tabela, figura 14)

---

## T006 — Análise de erros (RF-04) [US4]

- [X] T006 [US4] Criar `src/14_analise_erros.py`
  - **Entrada**: `relatorio\tabelas\previsoes_teste_proba.csv` (gerado no T004). Não carrega modelo nem treina.
  - **Saídas**: `relatorio\tabelas\erros_rf_classificacao.csv` (uma linha por mês do teste: real, previsto, probabilidade de alta, `alvo_acum_12m` e tipo VP/VN/FP/FN, 33 linhas); `relatorio\tabelas\erros_resumo.csv` (por ano 2023, 2024 e 2025 e por tipo de erro, média e máximo de `alvo_acum_12m` nos meses errados; mesma contagem para a logística); `relatorio\figuras\15_erros_rf_no_tempo.png` (série real, com os meses marcados como acerto, FP e FN).
  - **Esperado**: contagem VP 15, VN 4, FP 6, FN 8 (RF); soma dos erros por ano = 14; os tipos batem com a matriz do T004.
  - **Commit**: `feat: add error analysis of the final random forest` (script, duas tabelas, figura 15)
  - 🛑 **PARADA**: mostrar o resumo por ano e tipo e a figura 15.

---

## T007 — Variante com robusta (RF-06) [US5]

- [X] T007 [US5] Criar `src/15_sensibilidade_robusta.py` (condição C1)
  - **Reaproveitamento**: `importlib.import_module("09_treinar_modelos")` e chamar apenas as funções auxiliares (`nota_configuracao`, `ajustar_modelo` etc.), NUNCA o `main()` (é ele que grava `validacao_cruzada.csv`, `hiperparametros_escolhidos.csv` e `modelos_treinados.joblib`).
  - **Troca das variáveis**: `config.FEATURES_MODELO` é trocado por `FEATURES_MODELO_ROBUSTA` dentro de `try/finally`, que restaura a lista original mesmo com erro.
  - **Hash**: imprimir o SHA-256 de `validacao_cruzada.csv`, `hiperparametros_escolhidos.csv` e `modelos_treinados.joblib` antes e depois; o script confirma que são idênticos e dá erro se não forem.
  - **Verificação prévia**: repetir o caminho com as 13 variáveis e conferir as notas contra `validacao_cruzada.csv` (até 1e-12) antes de rodar a variante.
  - **Protocolo**: mesma validação cruzada, grades, pesos, semente e tolerâncias; treino e teste = `modelagem_*.csv` + as duas colunas do robusta de `dataset_mensal.csv` pela chave `mes`.
  - **Saídas (só com sufixo `_robusta`, ou tabelas novas do 15)**: `relatorio\tabelas\correlacao_arabica_robusta.csv` (níveis, var6m e var12m; treino e período inteiro), `relatorio\tabelas\sensibilidade_robusta.csv` (lado a lado: modelo, nota agrupada na CV e métricas no teste, base × robusta), `dados\processados\modelos_treinados_robusta.joblib` e `relatorio\figuras\16_arabica_vs_robusta.png` (as duas séries em base 100).
  - **Esperado**: as correlações batem com as impressas no T003; hashes da Fase B idênticos antes e depois; resultado reportado como está, inclusive se a variante for pior ou igual. A variante NÃO substitui o modelo final.
  - **Reconferir**: `git --no-pager status --short relatorio` sem nenhuma tabela da Fase B alterada.
  - **Commit**: `feat: add robusta sensitivity analysis` (`src/15_sensibilidade_robusta.py`, duas tabelas, figura 16; o `.joblib` é ignorado pelo Git)
  - 🛑 **PARADA**: mostrar os hashes, as correlações e a tabela lado a lado.

---

## T008 — Previsão em lote e drift (RF-07) [US6]

- [X] T008 [US6] Criar `src/16_prever_lote.py` e acrescentar `LIMITE_DRIFT_Z = 3` em `src/config.py`
  - **Uso**: `python src\16_prever_lote.py [AAAA-MM]`; sem argumento, usa o último mês com as 13 variáveis completas (2026-09).
  - **Previsão**: `rf_classificacao` (final) mais a logística para comparação, com classe prevista e probabilidade de alta, marcadas como indicativas (sem resultado real).
  - **Drift**: z-score de cada uma das 13 variáveis em relação à média e ao desvio do treino (do `StandardScaler` do pipeline, `ddof=0`); alerta se `|z| > LIMITE_DRIFT_Z`.
  - **Saídas**: `relatorio\tabelas\previsao_lote_2026-09.csv` e `relatorio\tabelas\monitoramento_drift_2026-09.csv`.
  - **Erros claros**: mês sem as 13 variáveis (por exemplo 2026-10) ou inexistente: mensagem que diz o que fazer e nenhum arquivo gravado.
  - **Esperado**: a previsão de 2026-09 concorda com o script 11 (RF e logística dizem "queda"); a tabela de drift lista as 13 variáveis com z e alerta.
  - **Commit**: `feat: add batch forecast and drift monitoring` (`src/config.py`, `src/16_prever_lote.py`, as duas tabelas de 2026-09)

---

## T009 — Painel Streamlit (RF-08) [US7]

- [X] T009 [US7] Criar `app/painel.py` (só leitura; não treina nada)
  - **Fontes**: os CSVs de `dados\processados` e `relatorio\tabelas` e `modelos_treinados.joblib` (só para mostrar os hiperparâmetros do RF); `src` entra no `sys.path`; constantes vêm do `config.py`.
  - **Abas**: (a) série do IPCA do café moído e variação em 12 meses; (b) previsão do último mês (classe, probabilidade, aviso de resultado indicativo); (c) tabela de métricas completas e matriz de confusão do RF; (d) importância das variáveis; (e) alertas de drift; (f) limitações em texto curto, com no mínimo estes 5 itens: amostra de teste pequena (33 linhas, cerca de 3 janelas independentes; FR-015); RF escolhido depois do teste, com a validação cruzada favorecendo a logística (0,7778 contra 0,5982; FR-014); só arábica no modelo principal, café moído é blend; previsões indicativas; dados até 2026-09. A aba Métricas e variáveis traz a ressalva da acurácia simples do T004. Mensagem clara se faltar tabela ("rode o script NN").
  - **Verificação**: `streamlit.testing.v1.AppTest` sem exceção; `streamlit run app\painel.py --server.headless true` como processo assíncrono, `curl http://localhost:8501/_stcore/health` devolve `ok`; depois encerrar com `Stop-Process -Id <PID>` do processo iniciado.
  - **Esperado**: o painel abre sem erro e nenhum arquivo de dados é alterado (comparar hashes antes e depois).
  - **Commit**: `feat: add read-only Streamlit dashboard` (`app/painel.py`)
  - 🛑 **PARADA**: o autor abre o painel (`streamlit run app\painel.py`) e salva as capturas em `relatorio\figuras\17_painel_previsao.png`, `18_painel_metricas.png`, `19_painel_drift.png` e `19_painel_drift_close.png` (detalhe com as 13 linhas da tabela de drift, que no painel exige rolagem). Depois, confirmar a existência dos 4 arquivos e commitar: `docs: add dashboard screenshots` (as quatro figuras).

---

## T010 — Testes automáticos (RF-09) [US8]

- [ ] T010 [US8] Criar `pytest.ini`, `tests/conftest.py` e os 4 arquivos de teste; acrescentar `METRICAS_ESPERADAS_FASE_B` em `src/config.py`
  - **`config.py`**: `METRICAS_ESPERADAS_FASE_B` com os valores do T002 (macro-F1, acurácia balanceada e RMSE dos 8 modelos).
  - **`pytest.ini`**: `pythonpath = src`, `testpaths = tests`.
  - **`tests/conftest.py`**: fixtures de leitura; mapeamento arquivo → script. Quando falta arquivo de `dados/`, o teste FALHA (não pula), com um dos três formatos da mensagem de `test_arquivos_ausentes.py` (script exato a rodar; para os arquivos dos scripts 01 a 04, restaurar o snapshot em vez de recoletar).
  - **`tests/test_divisao_temporal.py`**: 72 e 33 linhas, intervalo de 12 meses entre treino e teste, sem sobreposição de datas.
  - **`tests/test_sem_vazamento.py`**: ONI com defasagem mínima de 2 meses; nenhuma variável do modelo com dado posterior ao mês.
  - **`tests/test_reproducao_metricas.py`**: métricas do RF-01 (macro-F1, acurácia balanceada e RMSE) e do RF-02 (acurácia e F1 da classe alta), tolerância 1e-4.
  - **`tests/test_arquivos_ausentes.py`**: aponta as pastas do `config` para um diretório temporário (`tmp_path` com `monkeypatch`) e confere os três formatos de mensagem (sem caminho absoluto da máquina). Nunca mexe em arquivo real de `dados/`:
    - arquivos dos scripts 01 a 04 (`ipca_cafe_moido.csv`, `cambio.csv`, `clima_regioes.csv`, `oni.csv`): "`<arquivo>` não encontrado: restaure o snapshot de `dados/brutos/` (README, seção Reprodução). Recoletar com o script 0N traz meses novos e pode mudar os números do relatório.";
    - `arabica.csv` e `robusta.csv`: "`<arquivo>` não encontrado: rode o script 05 (lê a planilha local do Banco Mundial).";
    - arquivos de `dados/processados/` (e tabelas de `relatorio/tabelas/`): "`<arquivo>` não encontrado: rode o script NN."
  - **Comando**: `.\.venv\Scripts\python.exe -m pytest -q`.
  - **Esperado**: todos os testes passam; hashes de `dados\` iguais antes e depois do pytest.
  - **Commit**: `test: add pytest suite for split, leakage and metric reproduction` (`pytest.ini`, `tests/`, `src/config.py`)

---

## T011 — Documentação e fechamento (RF-10) [US8]

- [ ] T011 [US8] README, LICENSE, requirements-lock e pacote de retorno
  - **`README.md`**: passo a passo de 01 a 16, painel (`streamlit run app\painel.py`), testes (`pytest`), dependências (`requirements.txt`, `requirements-dev.txt`, `requirements-lock.txt`) e a regra de não recoletar dados. Seção "Reprodução", que define o termo: "snapshot de dados: cópia da pasta `dados/brutos/` de 2026-11-28, guardada pelo autor fora do repositório". Ela explica as duas situações: (1) a partir do snapshot preservado de `dados/brutos/`, executar os scripts 05 em diante reproduz as tabelas de `relatorio/tabelas/` byte a byte (prova: `git status --short relatorio` vazio); (2) seguir o README do zero, com recoleta pelos scripts 01 a 04, reproduz o método, mas os números podem diferir, porque as fontes trazem meses novos e podem revisar valores. A descrição do modelo final no README segue o FR-014 (escolha posterior ao teste; validação cruzada favoreceu a logística, 0,7778 contra 0,5982). Comandos conferidos um a um.
  - **`LICENSE`**: MIT, autor Marcio Rodrigues, 2026.
  - **`requirements-lock.txt`**: `pip freeze` do `.venv`, gravado em UTF-8 sem BOM; lista também as dependências indiretas do `streamlit`, cobertas pela aprovação registrada em `docs/registro-de-correcoes.md`.
  - **`docs\pacote-de-retorno-faseC.md`**: no formato do `pacote-de-retorno-faseb.md`, com as saídas reais de cada script (12 a 16, painel, testes), as tabelas e figuras 13 a 19, as respostas para as seções 4.3, 5.1, 5.2, 5.3, 6.1, 6.4 e 6.5, a ressalva da acurácia simples ("A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda."), a ressalva de que a escolha do RF foi posterior ao teste (a CV favoreceu a logística, 0,7778 contra 0,5982; FR-014), a ressalva de amostra pequena do teste (33 linhas, cerca de 3 janelas independentes; FR-015) e as decisões, desvios e limitações.
  - **Registro**: linha em `docs\registro-de-correcoes.md` para o fechamento da Fase C.
  - **Verificação final**: `pytest -q` passa; rodar de novo 12 a 16 e conferir que as tabelas não mudam (SC-010); com as tabelas já commitadas, rodar os scripts 05 a 16 a partir do snapshot preservado de `dados/brutos/` e conferir `git status --short relatorio` vazio (SC-011; figuras `.png` com a regra de comparação visual do T002); `git --no-pager status --short` só com o que a tarefa criou; nenhum arquivo de `dados/` movido ou apagado; `Get-Content docs\registro-de-correcoes.md -Tail 1` com `rf_classificacao` inteiro.
  - **Commits** (separados): `docs: update README and add MIT license` (`README.md`, `LICENSE`); `chore: add pinned requirements lock` (`requirements-lock.txt`); `docs: add phase C return package` (`docs/pacote-de-retorno-faseC.md`, `docs/registro-de-correcoes.md`)

---

## Dependências e ordem

| Tarefa | Depende de | Observação |
|--------|------------|------------|
| T001 | pré-condição (5 commits de documentação) | instala as dependências |
| T002 | T001 | MVP: bloqueia todas as outras |
| T003 | T002 | gera as colunas do robusta, necessárias no T007 |
| T004 | T002 | gera `previsoes_teste_proba.csv`, necessário no T006 |
| T005 | T004 | usa as constantes do `config.py` criadas no T004 |
| T006 | T004 | independente do T005 (podem trocar de ordem) |
| T007 | T003, T004 | reaproveita as funções do `09`; nunca chama o `main()` |
| T008 | T002 | usa `modelos_treinados.joblib` |
| T009 | T004, T008 (e a Fase B, T002) | lê o dataset e as tabelas dos scripts 10, 12 e 16 |
| T010 | T002, T004 | usa as constantes e os valores esperados |
| T011 | T001 a T010 | fechamento |

## Mapa: requisitos → tarefas

| Requisito | Tarefa |
|-----------|--------|
| RF-01 reprodutibilidade | T002 |
| RF-02 métricas completas | T004 |
| RF-03 diagnóstico de overfitting | T005 |
| RF-04 análise de erros | T006 |
| RF-05 robusta nos dados | T003 (tabela de correlações no T007) |
| RF-06 variante com robusta | T007 |
| RF-07 previsão em lote e drift | T008 |
| RF-08 painel | T009 |
| RF-09 testes | T010 |
| RF-10 documentação | T001 (dependências) e T011 |
| FR-011 (saídas em `relatorio/`) | todas as tarefas de scripts (T004 a T008) |
| FR-012, FR-013 (sem retreino com mudança, sem recoleta) | regras gerais 3 e 4; T002, T003 e T007 |
| FR-014, FR-015 (ressalvas do modelo final e do teste) | T009 (aba Limitações), T011 (README e pacote) |
| FR-016 (registro e commits) | regras gerais 9 e 10; todas as tarefas |
| SC-010 (tabelas idênticas em 2 execuções) e SC-011 (reprodução a partir do snapshot) | T011 (verificação final) |

## Critérios de aceitação (conferir no T011)

1. RF-01 confirmado antes de qualquer script novo (T002).
2. Tabelas em `relatorio/tabelas/` e figuras 13 a 19 em `relatorio/figuras/`.
3. Nenhum modelo da Fase B retreinado com mudança de configuração (hash do T007; `git status` limpo em `relatorio/tabelas/` das tabelas da Fase B).
4. Resultados relatados como estão, inclusive a variante com robusta.
5. `pytest` passa.
6. O painel abre sem erro.
7. A partir do snapshot preservado de `dados/brutos/`, os scripts 05 em diante reproduzem as tabelas byte a byte (`git status --short relatorio` vazio); a recoleta pelos scripts 01 a 04 reproduz o método, mas os números podem diferir (README, seção Reprodução).
