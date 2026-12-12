---

description: "Lista de tarefas da Fase D (Conab, clima do semiárido baiano, modelo de produção e alertas conservadores)"
---

# Tasks: Fase D — Conab, clima do semiárido baiano, modelo de produção e alertas conservadores

**Input**: `specs/003-fase-d-conab-clima-producao/` (spec.md, plan.md, research.md, data-model.md, contracts/interfaces.md, quickstart.md), constituição v1.3.0, `docs/preregistro-faseD.md` (seções 3.1 a 3.5 e adendos 3.6 e 3.7; commits `2fcd674`, `f32e310` e `884d5e1`) e seções 6, 7, 9 e 10 de `docs/prompt_copilot_faseD.md`.

**Prerequisites**: branch `003-fase-d-conab-clima-producao`; `pdfplumber` 0.11.10 já instalado e fixado (commit `3c761de`).

**Tests**: pedidos pela spec (FR-028 e US8). Cada história começa pelos testes dela, que devem falhar antes do código (RED). Os testes só leem arquivos reais já gerados; nunca gravam, movem ou apagam nada em `dados/` (usam `tmp_path` e `monkeypatch`).

**Ordem**: segue a seção 7 do prompt: US1 (robusta) e US2 (alertas) primeiro (não dependem de dados novos), depois Conab (US3), clima da Bahia (US4), dataset, análise exploratória e blocos (US5), previsão e painel (US6), atualização opcional (US7) e fechamento (US8).

## Formato e convenções

- `- [ ] T### [P] [US#] Descrição com caminho de arquivo`
- **[P]**: pode rodar em paralelo (arquivo diferente, sem dependência pendente).
- **[AUTOR]**: tarefa manual do autor. Tarefa marcada **BLOQUEADA POR** só começa depois que a do autor estiver feita. O agente nunca preenche, estima ou adivinha o que é do autor.
- **PARADA**: ponto de revisão do autor ao fim de cada história. Nada segue nem é commitado sem o OK dele.
- Commits (mensagens da seção 7 do prompt, com o trailer `Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>`) só depois da PARADA da história **e com a T002 concluída**. Cada commit usa caminhos explícitos (`git commit -- <caminhos>`), porque o `git add -f` da T040 deixa os dois CSV da Conab em stage e eles só podem entrar no commit da US3. Os testes de cada história entram no commit dela; o commit 13 (`test: ...`) fica para os testes transversais da US8. Texto com acentos gravado por arquivo, nunca por pipe do PowerShell, e conferido lendo o arquivo.
- **VC (verificação de checkpoint)**, definida em T004: `python -m pytest -q` passa; os 56 arquivos de `docs/hashes-faseC.txt` e os 3 da Fase B idênticos; `git diff` dos scripts `01` a `16` vazio; `src/config.py` só com linhas acrescentadas. Hash da Fase C diferente = **parar e perguntar** (seção 10).
- **Git: comandos destrutivos** (regra do autor, vale para a Fase D inteira): (1) nenhum comando que reescreva ou apague (`reset` em qualquer modo, `commit --amend`, `rebase`, `clean`, `checkout -- .`, `push --force`) sem aprovação expressa do autor; (2) nunca reescrever commit já enviado ao GitHub, nem os do pré-registro (`2fcd674`, `f32e310`, `884d5e1`); (3) antes de desfazer qualquer coisa, `git stash -u`, e só então agir. Um commit errado se corrige com commit novo (arquivo corrigido ou `git revert`).
- **REGISTRO**: linha nova em `docs/registro-de-correcoes.md` (tabela `| Data | Script | Erro | Causa | Correção |`), gravada em UTF-8 com `PYTHONUTF8=1`, finais de linha LF, sem tocar nas linhas existentes. Um erro real achado no meio de uma história ganha linha e commit `fix:` próprios (constituição, princípio V); decisões e desvios entram no commit da história.
- Cada script novo imprime o que gravou, não mostra caminho da máquina em mensagens de erro e grava só nomes novos (nunca sobrescreve arquivo da Fase A a C).
- **Saídas dos scripts** (regra do autor, 2026-12-11): toda execução de script das etapas novas grava a saída completa em `docs/saidas-faseD/saida_<script>[_<variação>].txt`, em UTF-8, versionada no commit da história; o pacote de retorno copia de lá, nunca da pasta da sessão. Comando: `cmd /c "set PYTHONUTF8=1&& .venv\Scripts\python.exe src\NN_nome.py [argumentos] > docs\saidas-faseD\saida_NN[_variacao].txt 2>&1"` (o `*>` do PowerShell 5 grava UTF-16 e o pipe estraga os acentos). Conferir lendo o arquivo (UTF-8, sem caminho da máquina). Cada execução tem um nome; rodadas repetidas (T067, T111) usam `_rodada1` e `_rodada2`.
- **Dados e modelos fora do Git** (regra do autor, 2026-12-11): `dados/` inteiro fica fora do Git, inclusive `modelo_producao.joblib` e `.json`, como os das Fases B e C; o snapshot e os scripts os reproduzem. Exceções, só por serem curadoria manual que não se regenera: `boletins.csv` e `conab_levantamentos.csv` (T040). O painel não lê `modelo_producao.*`: lê o resumo versionado `relatorio/tabelas/modelo_producao_resumo_faseD.csv` (gravado na T075).
- Pergunte ao autor (seção 10) se: precisar de dependência nova; valor da Conab ilegível, divergente ou sem data; plano B da Conab; estação do INMET com menos de 50% de meses válidos em 2015 a 2022; R ou Fase B divergindo mais de 1e-4; hash da Fase C mudando; regra do prompt em conflito com a constituição ou com o código.

## Phase 1: Setup

**Purpose**: partir de um estado conhecido e acionar cedo o que depende do autor.

- [X] T001 Conferir `git branch --show-current` = `003-fase-d-conab-clima-producao`, `git status --short` limpo, `python -m pytest -q` com 53 passando e `docs/preregistro-faseD.md` terminando na seção 3.7, com os 3 commits do pré-registro (`2fcd674`, `f32e310` e `884d5e1`) no histórico.
- [X] T002 [AUTOR] Revisar o `tasks.md` e autorizar o commit dos documentos do plano. **Concluída:** autorizado em 2026-12-11 com a mensagem `docs: update phase D plan and tasks with approved decisions` (leva `plan.md`, `research.md`, `spec.md`, `data-model.md`, `quickstart.md`, `contracts/interfaces.md`, `tasks.md` e `docs/registro-de-correcoes.md`). **BLOQUEIA**: T017 e todo commit de história.
- [X] T003 [AUTOR] **Comece já, em paralelo às US1 e US2.** Montar `dados/brutos/conab/boletins.csv` com as colunas `safra`, `levantamento` (1 a 4), `url`, `data_divulgacao` (AAAA-MM-DD, divulgação pública), `data_aproximada` (sim ou não) e `fonte_da_data`, cobrindo do último levantamento divulgado antes de 2016-01 até o mais recente divulgado na data da coleta (safras 2015 a 2026). Se só o mês da divulgação for conhecido, vale o último dia do mês e `data_aproximada = sim`; a data impressa no boletim nunca substitui a data pública. **BLOQUEIA**: T036, T037, T038, T039.

---

## Phase 2: Foundational (bloqueia todas as histórias)

- [X] T004 Acrescentar ao `specs/003-fase-d-conab-clima-producao/quickstart.md` (seção 1) o comando exato da VC: um bloco Python que lê `docs/hashes-faseC.txt`, recalcula o SHA-256 dos 56 arquivos (mesma regra de listagem da verificação de partida) e dos 3 da Fase B (SC-D02: `validacao_cruzada.csv` eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582, `hiperparametros_escolhidos.csv` 4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88, `modelos_treinados.joblib` 36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44), mais `git diff --numstat` dos scripts `01` a `16` e de `src/config.py` (zero linhas removidas). Rodar e confirmar 56 e 3 idênticos.
- [X] T005 Conferir o ambiente: `pip check` limpo, `import pdfplumber` funcionando, `requirements-lock.txt` com `pdfplumber==0.11.10` e `pillow` ainda 12.3.0.

**Checkpoint**: ponto de partida verificado; as histórias podem começar.

---

## Phase 3: User Story 1 — Modelo de produção com robusta (P1) 🎯 MVP

**Goal**: a variante com robusta (15 variáveis) vira o modelo de produção como artefato versionado (`modelo_producao.joblib` e `.json`), com a lista de 13 variáveis e os scripts `01` a `16` intactos.

**Independent Test**: carregar o modelo de produção e comparar as previsões nos 33 meses do teste com as de `modelos_treinados_robusta.joblib` (idênticas); a lista de variáveis lida do JSON bate com a decisão registrada (FR-008, FR-009).

**Decisão de desenho**: o `21` é construído em duas etapas. Aqui entra o modo `--somente-r` (verificação da Fase B, reprodução de R e gravação do modelo de produção na variante R, usando só `dataset_mensal.csv`, sem dado novo). A avaliação completa dos blocos chega na US5 e regrava o modelo com a variante decidida.

- [X] T006 [P] [US1] Criar `tests/test_producao.py` (RED): a lista `variaveis` de `modelo_producao.json` é igual à variante registrada em `origem`; com a variante R, o RF de teste dá macro-F1 0,6330 e AUC-ROC 0,7391 (±1e-4); as previsões nos 33 meses do teste são idênticas às de `modelos_treinados_robusta.joblib`; os 3 hashes da Fase B não mudaram; `config.FEATURES_MODELO` continua com 13 variáveis. Só leitura, sem gravar em `dados/`.
- [X] T007 [P] [US1] Acrescentar a `src/config.py` (só acréscimos): `FEATURES_PRODUCAO_BASE = list(FEATURES_MODELO_ROBUSTA)` (as 15 variáveis), `MODELO_PRODUCAO_JOBLIB`, `MODELO_PRODUCAO_JSON` (em `DADOS_PROCESSADOS`, ao lado de `modelos_treinados_robusta.joblib`) e `METRICAS_ESPERADAS_ROBUSTA` com os números de partida: CV agrupada do RF de classificação 0,6453, logística 0,7498, Ridge 31,2784, RF de regressão 34,6379; teste do RF macro-F1 0,6330, acurácia balanceada 0,6478, acurácia 0,6667, F1 da alta 0,7442, AUC-ROC 0,7391; RMSE de teste do RF de regressão 27,3014 e do Ridge 32,2740; tolerância 1e-4.
- [X] T008 [US1] Criar `src/21_avaliar_blocos.py` (etapa 1, `--somente-r`): importar `15_sensibilidade_robusta` por `importlib` e usar só `rodar_protocolo`, `metricas_teste`, `grades`, `hashes` e `conferir_com_fase_b` (nunca o `main()` do 15); conferir os 3 hashes da Fase B antes; reproduzir R (CV e teste) contra `METRICAS_ESPERADAS_ROBUSTA` e, mais estrito, contra `sensibilidade_robusta.csv`, dentro de 1e-4; fora disso, parar e perguntar ao autor (SC-D03). Trocar `config.FEATURES_MODELO` só num `try/finally`.
- [X] T009 [US1] No `src/21_avaliar_blocos.py`: gravar `modelo_producao.joblib` (`{"pipelines": {"rf_classificacao": Pipeline, "logistica": Pipeline}, "variaveis": [...], "hiperparametros": {...}}`, Pipeline = `StandardScaler` no passo `padronizar` + modelo no passo `modelo`) e `modelo_producao.json` com os campos `variaveis`, `variante`, `hiperparametros`, `origem`, `modelo_final` = `rf_classificacao`, `modelo_comparacao` = `logistica`, `treino_sha256` (colunas usadas, serialização fixa), `treino_linhas` = 72 e `data_geracao` (o único campo que pode diferir entre rodadas).
- [X] T010 [US1] No `src/21_avaliar_blocos.py`: `verificar_gravacao` próprio, que só aceita `modelo_producao.*`, nomes `*_faseD.*`, `politica_alertas_teste.csv`, `politica_alertas_teste_final.csv` e a figura `24_*` (o do 15 exige sufixo `_robusta`); hashes da Fase B conferidos de novo no fim; imprimir `config.FEATURES_MODELO restaurada: 13 variáveis`; marcar toda métrica de teste como "leitura não independente".
- [X] T011 [P] [US1] Atualizar `specs/003-fase-d-conab-clima-producao/contracts/interfaces.md` (linha do `21`: argumento `--somente-r`) e o `plan.md` (decisão D7) com o `21` em duas etapas.
- [X] T012 [US1] Rodar `python src/21_avaliar_blocos.py --somente-r` e guardar a saída em `docs/saidas-faseD/saida_21_somente_r.txt` (convertida da pasta da sessão para UTF-8; entra num commit próprio, porque a regra das saídas veio depois do commit da US1): R reproduzido dentro de 1e-4, hashes da Fase B iguais antes e depois, `modelo_producao.joblib` e `.json` gravados. Divergência ou hash diferente: **parar e perguntar**.
- [X] T013 [US1] Rodar `python -m pytest -q`: os 53 da Fase C mais os de `tests/test_producao.py` passando.
- [X] T014 [US1] Rodar a **VC**.
- [X] T015 [US1] REGISTRO: o `21` em duas etapas (`--somente-r`), o R reproduzido (números obtidos contra os esperados) e a ressalva de que a escolha da robusta é posterior ao teste.
- [X] T016 [AUTOR] [US1] **PARADA US1**: revisar `modelo_producao.json`, a saída do `21 --somente-r`, `test_producao.py` e a linha do registro; autorizar o commit.
- [X] T017 [US1] Commit `feat: adopt robusta variant as production model` (só depois do OK em T016 e com a T002 concluída; caminhos explícitos).

**Checkpoint**: US1 completa e testável sozinha.

---

## Phase 4: User Story 2 — Alertas conservadores (P1)

**Goal**: política de alertas do pré-registro (seção 3.4) como função pura, reutilizada pela previsão e pelo painel; "sem indicação" quando o sinal é fraco ou não confiável.

**Independent Test**: aplicar a política a probabilidades e condições sintéticas (`tests/test_alertas.py`) e conferir cada limiar, borda e precedência; depois classificar os 33 meses do teste com o modelo de produção (leitura não independente, limiares não ajustados).

- [X] T018 [P] [US2] Criar `tests/test_alertas.py` (RED), só com dados sintéticos: P ≤ 0,40 é "tendência de queda" e P ≥ 0,65 é "tendência de alta" (as bordas 0,40 e 0,65 pertencem a elas); 0,40 < P < 0,65 é "sem indicação" com A2; A1 dispara com |z| > 3 em qualquer variável de produção (|z| = 3 não dispara) e A3 com classes diferentes do RF e da logística; A1 e A3 forçam "sem indicação" mesmo com P fora da faixa; A4 dispara com levantamento da Conab com mais de 6 meses (6 não dispara) e com último mês de clima da Bahia a mais de 2 meses (2 não dispara); A5 dispara com z ≤ −1 em DOM_BASILIO ou PIATA (−1 dispara); A5 não se aplica quando a média climatológica da janela é menor que 0,5 mm/dia (0,5 aplica) e a mensagem diz isso; valor `None` vira "não calculável" (a mensagem do A5 diz que a janela está incompleta); A4 e A5 nunca mudam o estado; limiares e textos vêm de `config` (um `monkeypatch` nos limiares muda o resultado). Adendo 3.6c: `z_producao` usa `ddof = 0` (comparar com o desvio populacional calculado à mão; o resultado difere do `ddof = 1`). Adendo 3.6e: `classes_dos_modelos` pega as classes do `predict()` e P do `predict_proba`, com estimadores de brinquedo: P = 0,45 dá classe 0 (e não "queda" ou "alta"), e um estimador cujo `predict()` devolve 1 com P = 0,45 mantém a classe 1; nenhuma classe é recalculada por 0,40 ou 0,65.
- [X] T019 [P] [US2] Acrescentar a `src/config.py` (só acréscimos) os limiares da política (0,40 e 0,65; |z| > 3; 6 e 2 meses; z ≤ −1; 0,5 mm/dia; janela de 3 meses), os textos de cada alerta e os 4 textos fixos do painel, copiados **literalmente** da seção 3.4 de `docs/preregistro-faseD.md`, e os estados ("tendência de queda", "tendência de alta", "sem indicação").
- [X] T020 [US2] Criar `src/alertas.py` com `avaliar_alertas(p_rf, classe_rf, classe_logistica, z_producao, meses_desde_conab, atraso_clima_bahia_meses, z_chuva_3m, janela_seca)` conforme o contrato (devolve `{"estado": str, "alertas": [{"codigo", "texto", "valor", "muda_estado"}]}`), função pura, sem constante fixa no código. Definições do adendo 3.6: A3 usa a classe do `predict()` (limiar 0,5 do modelo); 0,40 e 0,65 valem só para o estado.
- [X] T021 [US2] Em `src/alertas.py`, acrescentar `z_producao(pipeline, X)`: z de cada variável de produção com `scaler.mean_` e `scale_` do pipeline (desvio padrão populacional, `ddof = 0`, como no script 16 e no adendo 3.6c), e `classes_dos_modelos(pipeline_rf, pipeline_logistica, X)` → `(p_rf, classe_rf, classe_logistica)`: P pelo `predict_proba` do RF e as classes pelo `predict()` de cada pipeline (adendo 3.6e).
- [X] T022 [US2] No `src/21_avaliar_blocos.py`: etapa "política de alertas nos 33 meses do teste" com o modelo de produção gravado, usando `classes_dos_modelos` e `z_producao`. Por mês: P do RF, classes do RF e da logística pelo `predict()`, z das variáveis, estado, `alvo_alta`, resultado (acerto, erro ou "sem indicação"). A4 e A5 não entram (informativos, não mudam o estado). Gravar `relatorio/tabelas/politica_alertas_teste.csv` e imprimir contagens e meses, marcado "leitura não independente; limiares não ajustados". Este arquivo registra o que o autor viu antes da decisão dos blocos e nunca é regravado depois.
- [X] T023 [US2] Rodar `python src/21_avaliar_blocos.py --somente-r` (saída em `docs/saidas-faseD/saida_21_somente_r_us2.txt`) e conferir `politica_alertas_teste.csv` (33 linhas; contagens coerentes com a política). O arquivo **não é regravado** depois: se o modelo final da US5 não for R, a T075 grava `politica_alertas_teste_final.csv`; se for R, só confere que os dois são idênticos. Não ajustar nenhum limiar depois de ver o resultado.
- [X] T024 [US2] Rodar `python -m pytest -q`: tudo passando, inclusive `tests/test_alertas.py`.
- [X] T025 [US2] Rodar a **VC**.
- [X] T026 [US2] REGISTRO: política de alertas implementada sem ajuste de limiar; A4 e A5 fora da classificação do teste (informativos) e o resultado nos 33 meses como leitura não independente; `politica_alertas_teste.csv` guardado como o que o autor viu antes da decisão dos blocos.
- [X] T027 [AUTOR] [US2] **PARADA US2**: revisar `src/alertas.py`, `tests/test_alertas.py` e `politica_alertas_teste.csv`; autorizar o commit.
- [X] T028 [US2] Commit `feat: add conservative alert policy` (só depois do OK em T027; caminhos explícitos).

**Checkpoint**: US1 e US2 entregues sem nenhum dado novo.

---

## Phase 5: User Story 3 — Dados de safra da Conab (P1)

**Goal**: produção da Conab por levantamento, com data de divulgação e regra "as-of", para H1 e H5 sem vazamento.

**Independent Test**: com a tabela conferida, nenhuma variável de um mês usa levantamento divulgado depois do último dia dele; alterar um levantamento futuro não muda os meses anteriores (SC-D04).

- [X] T029 [P] [US3] Criar `docs/mapa-fontes-conab.md`: cada fonte (boletim "Acompanhamento da safra brasileira de café", série histórica `CafeTotalSerieHist.xls`, `CafeArbicaSerieHist.xls` e `CafeConilonSerieHist.xls`, repositório SBICafé da UFV e demais usadas) com período, frequência, granularidade (Brasil e UF; arábica e conilon), acesso, formato e uso no projeto. Só o que for conferido nas páginas; lacuna fica como lacuna.
- [X] T030 [P] [US3] Criar `tests/test_conab_asof.py` (RED), com tabelas sintéticas em `tmp_path`: levantamento divulgado no último dia do mês entra, no dia 1 do mês seguinte não; dois levantamentos no mesmo mês, vale o de maior (`data_divulgacao`, `safra`, `levantamento`); mês antes do primeiro levantamento fica ausente; alterar um levantamento futuro não muda os meses anteriores; `conab_var_prod_total` = 100 × (`prod_total` / `prod_total_anterior` − 1) e `conab_bienal_arabica` = +1, −1 ou 0; `conab_meses_desde_divulgacao` em meses de calendário (adendo 3.6, item a); validações: |arábica + conilon − total| ≤ 1,0 mil sacas (1,0 passa, 1,01 falha), datas em ordem por (safra, levantamento), revisão do valor "anterior" só relata, levantamentos faltantes listados, linha com `conferido ≠ sim` é erro; `trocas_de_sinal` (H5) conta as trocas de sinal da variação anual (série sintética com 0, 1 e várias trocas; variação igual a zero não conta como troca).
- [X] T031 [US3] Acrescentar a `src/config.py` (só acréscimos): pasta `dados/brutos/conab/` (`boletins.csv`, `conab_levantamentos.csv`, `conab_extraido.csv`, `pdf/`), tolerância da soma (1,0 mil sacas), primeiro mês do dataset (2016-01) e os nomes das colunas da tabela.
- [X] T032 [US3] Criar `src/conab_asof.py` com `validar_levantamentos(tabela)` (DataFrame com `regra`, `safra`, `levantamento`, `valor`, `limite`, `resultado` em ok, falha ou relato) e `variaveis_conab(meses, levantamentos)`: para cada mês, o levantamento de maior (`data_divulgacao`, `safra`, `levantamento`) com `data_divulgacao` ≤ último dia do mês; colunas `conab_var_prod_total`, `conab_bienal_arabica`, `conab_safra_ref`, `conab_lev_ref`, `conab_data_divulgacao_ref` e `conab_meses_desde_divulgacao`. Só dado com `conferido = sim`. Acrescentar `trocas_de_sinal(serie)` (contagem de trocas de sinal da variação anual do arábica, usada na T064).
- [X] T033 [US3] Criar `src/17_conab_levantamentos.py` (base): ler `boletins.csv`, baixar os PDFs para `dados/brutos/conab/pdf/` com `requests`, gravar o SHA-256 de cada um; `--offline` não baixa nada e só processa os PDFs já presentes (PDF listado e ausente em `--offline` é erro, sem caminho da máquina na mensagem).
- [X] T034 [US3] No `src/17_conab_levantamentos.py`: `--extrair` com `pdfplumber` (decisão D3, aprovada): localizar as 3 tabelas "Comparativo de área em produção, produtividade e produção" (café total, arábica, conilon), extrair as linhas BRASIL e BA (9 números por linha, separador de milhar "." e decimal ","), gravar o **rascunho** `dados/brutos/conab/conab_extraido.csv` sempre com `conferido = não` e com `url`, `pagina` e `sha256_pdf`. Falha de extração fica listada e a célula vazia; o script nunca preenche valor e nunca grava `conferido = sim`.
- [X] T035 [US3] No `src/17_conab_levantamentos.py`: ler `conab_levantamentos.csv`; linha com `conferido ≠ sim` interrompe com mensagem clara; gravar `relatorio/tabelas/conab_validacao.csv` (soma ±1,0, datas em ordem, revisões como relato, levantamentos faltantes, cobertura).
- [X] T036 [US3] **BLOQUEADA POR T003.** Rodar `python src/17_conab_levantamentos.py` com rede (saída em `docs/saidas-faseD/saida_17.txt`): baixar os PDFs e registrar os SHA-256. PDF que não baixa, data faltando ou valor divergente: **parar e perguntar**.
- [X] T037 [US3] **BLOQUEADA POR T003 e T036.** Rodar `python src/17_conab_levantamentos.py --extrair` (saída em `docs/saidas-faseD/saida_17_extrair.txt`) e entregar ao autor o rascunho com o relatório de linhas extraídas, falhas e células vazias.
- [X] T038 [AUTOR] [US3] **BLOQUEADA POR T037.** Conferir cada linha do rascunho contra o PDF, transcrever as que falharam e gravar `dados/brutos/conab/conab_levantamentos.csv` com `conferido = sim` em 100% das linhas (SC-D05). Valor ilegível, divergente entre tabelas ou entre o PDF e a notícia, ou sem data de divulgação: avisar, sem preencher. Plano B (série histórica) só com aprovação explícita. **BLOQUEIA**: T039, T040, T042, T061 a T067, T072 a T076, T085 a T088, T115 e T116.
- [X] T039 [US3] **BLOQUEADA POR T038.** Rodar `python src/17_conab_levantamentos.py --offline` (saída em `docs/saidas-faseD/saida_17_offline.txt`): `conab_validacao.csv` sem falha (soma ≤ 1,0 mil sacas, datas em ordem, 100% conferido); relatar revisões entre levantamentos, datas aproximadas e levantamentos faltantes.
- [X] T040 [US3] **BLOQUEADA POR T038.** `git add -f dados/brutos/conab/boletins.csv dados/brutos/conab/conab_levantamentos.csv` (pequenas, públicas e de curadoria manual); conferir com `git status --short` que só esses dois estão adicionados, sem PDF e sem `conab_extraido.csv`. Eles ficam em stage até o commit da US3 (T044); todos os commits intermediários usam `git commit -- <caminhos>` para não levá-los.
- [X] T041 [US3] Rodar `python -m pytest -q` e a **VC**.
- [X] T042 [US3] REGISTRO: a execução da decisão D3 (linhas extraídas pelo `pdfplumber` contra as conferidas, falhas de extração e correções do autor), datas aproximadas, revisões entre levantamentos, plano B usado ou não, e o `git add -f` dos dois CSV.
- [X] T043 [AUTOR] [US3] **PARADA US3**: revisar `mapa-fontes-conab.md`, `conab_validacao.csv`, `src/conab_asof.py` e os testes; autorizar o commit.
- [X] T044 [US3] Commit `feat: add conab crop surveys with as-of rule`, incluindo os dois CSV com `git add -f` e as saídas `docs/saidas-faseD/saida_17*.txt` (só depois do OK em T043).

**Checkpoint**: tabela da Conab conferida e regra "as-of" testada.

---

## Phase 6: User Story 4 — Clima do semiárido baiano e da Chapada Diamantina (P1)

**Goal**: NASA POWER (DOM_BASILIO, PIATA, BRUMADO) e INMET (A433, A430, opcional A425), validados entre si, mais as variáveis de H8.

**Independent Test**: processar os dados já baixados (`--offline`), conferir completude por estação e ano e a validação NASA POWER contra INMET; variáveis de H8 só com dados até o mês.

**Paralelismo**: esta história **não depende** do autor para a Conab; pode andar enquanto T038 não termina.

- [X] T045 [US4] Acrescentar a `src/config.py` (só acréscimos): pontos (DOM_BASILIO −13,7565/−41,7677; PIATA −13,155556/−41,774167; BRUMADO −14,181944/−41,672222), estações INMET (A433, A430, A425 opcional), mínimo de 80% das horas com registro de chuva, mínimo de 50% de meses válidos em 2015 a 2022, climatologia 2015 a 2022, janela de 3 meses, pasta de cache dos ZIPs (fora do repositório) e a URL de https://portal.inmet.gov.br/dadoshistoricos.
- [X] T046 [US4] Criar `src/clima_bahia.py` (parte 1): `power_json_para_tabela(json_resposta, ponto)` (mesmos parâmetros `PRECTOTCORR,T2M_MIN`, `community=ag` e `-999` → NaN do script 03, mais `T2M_MAX`; ignora a chave que termina em "13"), `anomalia_mensal(serie, ano_fim_climatologia)`, `defasar(serie, meses)` **na mesma ordem de operações do script 06** (`groupby(mes_do_ano).mean()` sobre `ano <= ANO_FIM_TREINO`, depois `valor − map(média)`, depois `shift`) e `media_pontos(tabela_pontos, pontos)` (média simples por mês que exige todos os pontos, `skipna=False`; se um faltar, o mês fica ausente, adendo 3.7d). Decisão D2: função nova, sem tocar no `06`.
- [X] T047 [US4] Criar `tests/test_clima_bahia.py` (parte 1): **teste de igualdade da D2**: aplicar `media_pontos` (com `skipna=False`), `anomalia_mensal` e `defasar` aos 4 pontos originais (`clima_pontos.csv`) e reproduzir `chuva_anom`, `tempmin_anom`, `chuva_anom_l3`, `chuva_anom_l6`, `tempmin_anom_l3` e `tempmin_anom_l6` de `dataset_mensal.csv` com diferença máxima de 1e-12 (os 4 pontos originais não têm mês com falta parcial, então `skipna=False` não muda nada; o teste afirma isso: nenhum mês com falta parcial nos 4 pontos); `media_pontos` com DOM_BASILIO e PIATA sintéticos: os dois presentes dão a média simples; um ausente dá média ausente (nunca o valor do outro ponto); −999 vira ausente; a variável só usa dados até o mês (no padrão de `test_variavel_so_usa_dados_ate_o_mes`, alterando dados posteriores).
- [X] T048 [US4] Em `src/clima_bahia.py` (parte 2), conforme os adendos 3.6 e 3.7: `z_chuva_3m(serie_mensal, mes_previsao)` → `(z, media_climatologica, janela_seca, meses_da_janela)`, por ponto: a janela são 3 meses de calendário consecutivos que terminam no último mês com dado do ponto até o mês da previsão (se faltar algum dos 3, devolve `None` para o ponto, sem preencher); climatologia = mesma janela em cada ano, só com janelas inteiras dentro de 2015-01 a 2022-12 (7 quando cruza a virada do ano); desvio padrão populacional (`ddof = 0`); estação seca quando a média climatológica < 0,5 mm/dia. Acrescentar `atraso_clima_bahia(tabela_pontos, mes_previsao, pontos)`: meses de calendário entre o **mais antigo** dos últimos meses com dado de DOM_BASILIO e PIATA e o mês da previsão (3.7b). As duas funções só leem o NASA POWER (3.7c), nunca o INMET.
- [X] T049 [US4] Em `tests/test_clima_bahia.py` (parte 2), com séries sintéticas: 7 janelas quando cruza o ano e 8 quando não; `ddof = 0`; a janela termina no último mês com dado do ponto (não no mês da previsão); mês faltando na janela devolve `None`; média climatológica exatamente 0,5 não é estação seca; `meses_da_janela` correto; `atraso_clima_bahia`: usa o ponto mais atrasado (DOM_BASILIO em 2026-06 e PIATA em 2026-04, previsão 2026-09: atraso 5), conta meses de calendário (virada de ano) e dá `None` se algum ponto não tem dado nenhum.
- [X] T050 [US4] Em `src/clima_bahia.py` (parte 3): `ler_inmet_csv(origem)` (acha as colunas por nome, `latin-1`, separador `;`, decimal `,`, `-9999` → ausente, linhas de metadados no topo, `;` no fim da linha, colunas vazias, datas dos dois formatos), `agregar_inmet(horario, minimo_horas=0.80)` (UTC → UTC−3 antes do dia local; horário → diário → mensal: chuva total e mm/dia, média das máximas e das mínimas; mês válido só com ≥ 80% das horas com registro de chuva, senão ausente) e `validar_power_inmet(power, inmet)` (meses válidos em comum, correlação da chuva mensal, correlação das anomalias, viés médio em mm/dia, por estação).
- [X] T051 [US4] Criar `src/18_clima_bahia.py` (NASA POWER): baixar os 3 pontos de 2015-01 ao último mês disponível, gravar `dados/brutos/clima_pontos_bahia.csv` (`ponto`, `mes`, `chuva_mm_dia`, `temp_min_c`, `temp_max_c`), conferir e imprimir se dois pontos caem na mesma célula da grade (séries idênticas; DOM_BASILIO e BRUMADO estão a cerca de 48 km). `--offline` lê só o arquivo já gravado.
- [X] T052 [US4] No `src/18_clima_bahia.py` (INMET): baixar os ZIPs de 2015 a 2026 para o cache fora do repositório, registrar o SHA-256 de cada um, copiar para `dados/brutos/inmet/` só os CSV das estações; gravar `dados/brutos/inmet_mensal.csv` (`estacao`, `mes`, `chuva_mm_dia`, `chuva_total_mm`, `temp_max_c`, `temp_min_c`, `pct_horas_chuva`, `mes_valido`) e `relatorio/tabelas/inmet_completude.csv` (`estacao`, `ano`, `meses_validos`, `meses_totais`, `pct_meses_validos`, mais o resumo por estação de 2015 a 2022); estação com menos de 50% de meses válidos em 2015 a 2022 interrompe e pergunta ao autor. `--offline` nunca usa a rede (adendo 3.7e): lê primeiro `dados/brutos/inmet/` e, só se o CSV de uma estação faltar ali, extrai do ZIP que já está no cache. Meses depois de 2026-06 nunca alimentam o modelo.
- [X] T053 [US4] Rodar `python src/18_clima_bahia.py` com rede (saída em `docs/saidas-faseD/saida_18.txt`); imprimir a validação NASA POWER contra INMET. Se o download automático do INMET falhar, seguir para T054.
- [X] T054 [AUTOR] [US4] *(não se aplicou: o download automático funcionou)* **Só se o download do INMET falhar:** baixar pelo portal os ZIPs anuais de 2015 a 2026 e colocá-los na pasta de cache configurada; avisar. Depois, o agente roda `python src/18_clima_bahia.py --offline` (saída em `docs/saidas-faseD/saida_18_offline.txt`).
- [X] T055 [US4] Copiar trechos reais pequenos (cabeçalho e algumas linhas) de pelo menos 3 anos diferentes para `tests/amostras/` e completar `tests/test_clima_bahia.py` (parte 3): o leitor lê os formatos dos anos diferentes; `-9999` vira ausente; a virada de dia UTC → UTC−3; o limite de 80% das horas (79% inválido, 80% válido). Ajustar `ler_inmet_csv` ao formato real confirmado no download.
- [X] T056 [US4] Revisar as saídas reais: completude por estação e ano (SC-D06), registro dos pares de pontos na mesma célula, validação NASA POWER contra INMET, lacunas de Piatã. Estação abaixo de 50% de meses válidos em 2015 a 2022: **parar e perguntar**.
- [X] T057 [US4] Rodar `python -m pytest -q` e a **VC**.
- [X] T058 [US4] REGISTRO: o formato e a URL reais do INMET (decisão D5), eventual download manual (T054), lacunas, células iguais do NASA POWER e a implementação da D2 e dos adendos 3.6 (b, c e d) e 3.7 (a, b, c, d e e), com o resultado do teste de igualdade a 1e-12 e `skipna=False`.
- [ ] T059 [AUTOR] [US4] **PARADA US4**: revisar `clima_bahia.py`, `inmet_completude.csv`, a validação e os testes (incluindo a igualdade a 1e-12); autorizar o commit.
- [ ] T060 [US4] Commit `feat: add bahia semiarid and chapada diamantina climate data` (só depois do OK em T059; caminhos explícitos, com as saídas `docs/saidas-faseD/saida_18*.txt` e sem os CSV da Conab em stage).

**Checkpoint**: clima da Bahia coletado, validado e testado.

---

## Phase 7: User Story 5 — Avaliação dos blocos com regra pré-registrada (P1)

**Goal**: dataset da Fase D, análise exploratória e avaliação de R, R+C, R+B e R+C+B pela regra 3.3, sem usar o teste; o modelo de produção é regravado com a decisão.

**Independent Test**: R reproduzido dentro de 1e-4; notas de CV de cada configuração impressas; a decisão conferida à mão pela regra.

**BLOQUEADA POR T038 (Conab conferida) e pela US4.**

### Dataset (item 8 da seção 7)

- [X] T061 [US5] Criar os testes de dado real (RED, só leitura) em `tests/test_conab_asof.py` e `tests/test_clima_bahia.py`: `dataset_mensal_faseD.csv` com 129 linhas (2016-01 a 2026-09) e colunas antigas idênticas às de `dataset_mensal.csv`; **SC-D04**: para todo mês, `conab_data_divulgacao_ref` ≤ último dia do mês; `chuva_anom_ba_l3` e `chuva_anom_ba_l6` sem dado posterior ao mês e ausentes nos meses em que DOM_BASILIO ou PIATA falta (`skipna=False`); nenhuma das 4 colunas auxiliares (`conab_safra_ref`, `conab_lev_ref`, `conab_data_divulgacao_ref`, `conab_meses_desde_divulgacao`) aparece em `FEATURES_MODELO`, `FEATURES_PRODUCAO_BASE` nem nas listas dos blocos.
- [X] T062 [US5] Criar `src/19_dataset_faseD.py`: `dataset_mensal_faseD.csv` = `dataset_mensal.csv` (todas as colunas e linhas idênticas, mesmas 129 linhas) mais `conab_var_prod_total`, `conab_bienal_arabica`, `chuva_anom_ba_l3` (média simples de DOM_BASILIO e PIATA por `media_pontos`, que exige os dois pontos no mês (`skipna=False`; se um faltar, a média do mês fica ausente), anomalia contra a média do mês em 2015 a 2022, defasagem de 3 meses), `chuva_anom_ba_l6` (defasagem de 6) e as auxiliares `conab_safra_ref`, `conab_lev_ref`, `conab_data_divulgacao_ref` e `conab_meses_desde_divulgacao` (nunca entram em modelo). Parar se colunas antigas diferirem do original ou houver levantamento não conferido; imprimir os ausentes de cada coluna nova e em que linhas (ausente continua ausente, nunca preenchido).
- [X] T063 [US5] Rodar `python src/19_dataset_faseD.py` (saída em `docs/saidas-faseD/saida_19.txt`) e conferir: 129 linhas, colunas antigas idênticas, ausentes impressos; `python -m pytest -q` e a **VC**.

### Análise exploratória (item 9 da seção 7)

- [X] T064 [US3] Criar `src/20_eda_faseD.py` (Conab): `relatorio/tabelas/conab_producao_por_safra.csv` e `conab_alternancia_arabica.csv` (sinal da variação anual do arábica e contagem de trocas de sinal por `conab_asof.trocas_de_sinal`, testada na T030) e as figuras `20_conab_producao_bienalidade.png` e `21_conab_vs_alvo.png` (degraus as-of com as datas de divulgação marcadas), com a nota de resultado indicativo. A figura 21 e as tabelas são **descritivas**: usam `alvo_acum_12m` de todo o período, inclusive o teste, e não decidem nada (nota na figura: "leitura não independente").
- [X] T065 [US4] No `src/20_eda_faseD.py` (clima): `validacao_power_inmet.csv` e as figuras `22_validacao_power_inmet.png` (Brumado e Piatã) e `23_chuva_bahia_anomalias.png` (Dom Basílio e Piatã, de 2015 ao último mês).
- [X] T066 [US5] No `src/20_eda_faseD.py`: `correlacao_blocos_alvo_treino.csv` (Pearson das 4 variáveis novas com `alvo_alta` e `alvo_acum_12m`, só no treino, como na tabela de correlações da Fase B).
- [X] T067 [US5] Rodar o `20` duas vezes (saídas em `docs/saidas-faseD/saida_20_rodada1.txt` e `saida_20_rodada2.txt`) e comparar o SHA-256 das 4 tabelas e das 4 figuras (byte a byte iguais, parte do SC-D09); `python -m pytest -q` e a **VC**.
- [X] T068 [AUTOR] [US5] **PARADA parcial (antes da avaliação dos blocos)**: revisar o dataset e a análise exploratória (as tabelas e a figura 21 já usaram o alvo de forma descritiva, T064 e T066; nada ali decide); autorizar a avaliação dos blocos.

### Avaliação dos blocos (item 10 da seção 7)

- [X] T069 [P] [US5] Criar `tests/test_blocos.py` (RED) para `blocos.decidir(notas, tolerancia=0.03)`, função pura, conforme a seção 3.3 do pré-registro: um bloco só entra se R + bloco superar R em **mais de** 0,03 (diferença exatamente 0,03 não entra); só C passa → R+C; só B passa → R+B; os dois passam e R+C+B não supera o melhor bloco isolado em mais de 0,03 → fica o bloco isolado de maior nota; os dois passam e R+C+B supera o melhor isolado em mais de 0,03 → R+C+B; se a diferença entre R+C e R+B for de até 0,03 (exatamente 0,03 inclusive), fica R+C, mesmo com R+B maior; com R+B acima de R+C por mais de 0,03, fica R+B; nenhum bloco passando → R; devolve `{"variante", "blocos", "motivo"}`. Também: `decidir` só recebe notas de CV (a assinatura não tem parâmetro para logística, regressão nem teste, conforme "a logística, a regressão e o teste não decidem") e as 4 listas de variáveis de `blocos` nunca contêm as 4 colunas auxiliares da Conab.
- [X] T070 [P] [US5] Acrescentar a `src/config.py` (só acréscimos): `FEATURES_BLOCO_C` (`conab_var_prod_total`, `conab_bienal_arabica`), `FEATURES_BLOCO_B` (`chuva_anom_ba_l3`, `chuva_anom_ba_l6`), as 4 variantes e a tolerância 0,03.
- [X] T071 [US5] Criar `src/blocos.py` com as listas de variáveis das 4 variantes e `decidir`.
- [X] T072 [US5] No `src/21_avaliar_blocos.py` (etapa completa, sem `--somente-r`): montar as 4 variantes juntando as colunas a `modelagem_treino.csv` e `modelagem_teste.csv` por `merge` em `mes` com `validate="one_to_one"`, mantendo 72 e 33 linhas; valor ausente em qualquer variável da variante interrompe com pergunta ao autor; rodar `rodar_protocolo` para R, R+C, R+B e R+C+B (mesmas grades, CV temporal, pesos, semente 42 e desempate), com `config.FEATURES_MODELO` restaurada num `try/finally` a cada variante; imprimir a nota de cada configuração, como na saída do 15.
- [X] T073 [US5] No `src/21_avaliar_blocos.py`: chamar `blocos.decidir` só com a nota agrupada (macro-F1) de CV do RF de classificação na configuração escolhida de cada variante (a logística, a regressão e o teste não entram na decisão); imprimir e gravar `relatorio/tabelas/decisao_blocos_faseD.txt` (notas, aplicação da regra e decisão).
- [X] T074 [US5] No `src/21_avaliar_blocos.py`: métricas de teste das 4 variantes (acurácia, precisão, recall e F1 por classe, macro-F1, acurácia balanceada, AUC-ROC, matriz de confusão), regressão (Ridge e RF) com RMSE e MAE na CV e no teste, tudo marcado "leitura não independente" e sem decidir; `comparacao_blocos_faseD.csv`, `coeficientes_importancias_faseD.csv` (coeficientes padronizados da logística e importâncias do RF, sinal esperado contra obtido para H1 e H5, negativos, e H8 conforme 3.1), `erros_producao_faseD.csv` (erros por ano e tipo, produção contra o de 13 variáveis) e a figura `24_comparacao_blocos_cv.png`.
- [X] T075 [US5] No `src/21_avaliar_blocos.py`: regravar `modelo_producao.joblib` e `.json` com a lista de variáveis da decisão (15, 17 ou 19), a `origem` com a nota de CV de cada variante e os hiperparâmetros; gravar também `relatorio/tabelas/modelo_producao_resumo_faseD.csv` (**versionado**; colunas `item`, `modelo`, `nome`, `valor`: uma linha por variável, por hiperparâmetro e por metadado — variante, origem, `modelo_final`, `modelo_comparacao`, `treino_sha256` e `treino_linhas` —, sem `data_geracao`, para ficar byte a byte igual entre rodadas; é de onde o painel lê); regerar a política de alertas dos 33 meses com o modelo final **sem sobrescrever** o `politica_alertas_teste.csv` da US2 (o que o autor viu antes da decisão dos blocos): se o modelo final não for R, gravar `relatorio/tabelas/politica_alertas_teste_final.csv` e imprimir o que mudou em relação ao arquivo da US2; se for R, só conferir que o resultado é idêntico ao arquivo da US2 (SHA-256 igual) e não gravar nada; restaurar o `config` e imprimir `config.FEATURES_MODELO restaurada: 13 variáveis`.
- [X] T076 [US5] Guardar o SHA-256 de `politica_alertas_teste.csv` e rodar `python src/21_avaliar_blocos.py` (saída em `docs/saidas-faseD/saida_21.txt`): hashes da Fase B iguais antes e depois, `politica_alertas_teste.csv` com o mesmo SHA-256 depois, R reproduzido (SC-D03), notas, decisão. R fora de 1e-4 ou hash diferente: **parar e perguntar**. Relatar tudo, inclusive "nenhum bloco entrou" e sinais contrários ao esperado (SC-D12); nenhuma regra é alterada depois do resultado.
- [X] T077 [US5] Conferir a decisão à mão pela regra 3.3 contra `decisao_blocos_faseD.txt` e completar `tests/test_producao.py` (se a produção ficar em R, macro-F1 0,6330 e AUC-ROC 0,7391 e `politica_alertas_teste.csv` com o mesmo SHA-256 de antes da T076; senão, `variaveis` do JSON igual à decisão gravada, `politica_alertas_teste.csv` da US2 intacto e `politica_alertas_teste_final.csv` com 33 linhas). Em qualquer caso, o resumo `modelo_producao_resumo_faseD.csv` tem as mesmas variáveis, na mesma ordem, e os mesmos hiperparâmetros e metadados do JSON, e não tem `data_geracao`.
- [X] T078 [US5] Rodar `python -m pytest -q` e a **VC**.
- [X] T079 [US5] REGISTRO: a decisão dos blocos (SC-D07), o desvio da `politica_alertas_teste_final.csv` (gravada ou só conferida) e qualquer outro desvio; texto para o painel e o pacote: a escolha da variante com robusta é posterior ao teste e a validação cruzada quase não confirmou o ganho.
- [X] T080 [AUTOR] [US5] **PARADA US5**: revisar o dataset, a análise exploratória, `decisao_blocos_faseD.txt`, `comparacao_blocos_faseD.csv`, os coeficientes, `modelo_producao.json` e `modelo_producao_resumo_faseD.csv`; autorizar os commits.
- [X] T081 [US5] Commit `feat: build phase D dataset` (`src/19_dataset_faseD.py`, testes do dataset e `docs/saidas-faseD/saida_19.txt`).
- [X] T082 [US5] Commit `feat: add phase D exploratory analysis` (`src/20_eda_faseD.py`, tabelas, figuras 20 a 23 e `docs/saidas-faseD/saida_20_rodada*.txt`).
- [X] T083 [US5] Commit `feat: evaluate conab and bahia climate blocks` (`src/blocos.py`, `src/21_avaliar_blocos.py`, `tests/test_blocos.py`, tabelas, inclusive `relatorio/tabelas/modelo_producao_resumo_faseD.csv`, figura 24 e `docs/saidas-faseD/saida_21*.txt`).

**Checkpoint**: modelo de produção final gravado, com a decisão pela regra pré-registrada.

---

## Phase 8: User Story 6 — Painel com estado do mês e contexto da família (P2)

**Goal**: previsão com estado do mês e alertas, e painel com a aba nova de contexto regional.

**Independent Test**: `AppTest` sem exceção, `/_stcore/health` devolvendo `ok`, os 4 textos obrigatórios presentes e nenhuma recomendação nem dado da propriedade.

**BLOQUEADA POR** US5 e T038.

- [X] T084 [US6] Acrescentar a `tests/test_producao.py` (RED): `22` nunca lê `modelagem_teste.csv`; mês inválido e variável ausente dão erro sem caminho da máquina; mês padrão é 2026-09. Criar `tests/test_painel.py` (RED): `AppTest` sem exceção; os 4 textos fixos presentes; nenhuma palavra de recomendação (comprar, vender, segurar, estocar), salvo a frase fixa "Previsão indicativa; não é recomendação de compra, venda ou estocagem."; nenhum dado da propriedade; a lista de variáveis, os hiperparâmetros e a origem mostrados vêm de `modelo_producao_resumo_faseD.csv` (o painel não lê `modelo_producao.json` nem o `joblib`, que ficam fora do Git), e sem esse arquivo a aba mostra o script a rodar (`21`) e para; a aba de contexto mostra **quais são os 3 meses da janela do A5** (adendo 3.6d) e, quando o A5 de um ponto não é calculável por falta de mês, o aviso de janela incompleta, sem valor preenchido (3.7a). Em `tests/test_producao.py`: A4 e A5 e o atraso do clima não dependem de `inmet_mensal.csv` (o `22` roda sem esse arquivo, 3.7c) e a mensagem de erro de mês inválido não contém caminho da máquina.
- [X] T085 [US6] Criar `src/22_prever_producao.py [AAAA-MM]`: mês padrão = último com todas as variáveis de produção; ler `modelo_producao.*` e a lista de variáveis do JSON (nunca lista fixa), conferindo que `modelo_producao_resumo_faseD.csv` tem as mesmas variáveis e hiperparâmetros e parando se divergirem; classe e probabilidade de alta do RF final e da logística; modelo de 13 variáveis só como referência; drift das variáveis de produção (z com `ddof = 0`); estado e alertas via `alertas.avaliar_alertas`, com `conab_meses_desde_divulgacao` (A4: mais de 6) e o atraso do clima como meses de calendário entre o **mais antigo dos últimos meses de DOM_BASILIO e PIATA** (só NASA POWER, `clima_pontos_bahia.csv`; adendos 3.7b e 3.7c) e o mês da previsão, via `clima_bahia.atraso_clima_bahia` (A4: mais de 2); z do drift via `alertas.z_producao` e classes via `alertas.classes_dos_modelos`; gravar `previsao_producao_AAAA-MM.csv`, `alertas_AAAA-MM.csv` e `monitoramento_drift_producao_AAAA-MM.csv`; mesmos avisos do script 16. Nunca treina e nunca lê o teste.
- [X] T086 [US6] No `src/22_prever_producao.py`: `contexto_conab_AAAA-MM.csv` (último levantamento: Brasil, arábica, conilon, Bahia e Bahia arábica, data de divulgação e bienalidade) e `contexto_chuva_bahia_AAAA-MM.csv` (chuva dos últimos 12 meses em DOM_BASILIO e PIATA contra o normal de 2015 a 2022, z de 3 meses e os meses da janela do A5; se faltar algum dos 3 meses de um ponto, a linha dele diz "janela incompleta" e o z fica vazio).
- [X] T087 [US6] No `src/22_prever_producao.py`: para 2026-09, imprimir lado a lado a previsão da Fase C (RF de 13 variáveis, probabilidade de alta 0,1638) e a de produção.
- [X] T088 [US6] Rodar `python src/22_prever_producao.py` e `python src/22_prever_producao.py 2026-09` (saídas em `docs/saidas-faseD/saida_22.txt` e `saida_22_2026-09.txt`); conferir tabelas, estado e alertas.
- [X] T089 [US6] `app/painel.py` (aba Previsão): ler a lista de variáveis, os hiperparâmetros e a origem de `relatorio/tabelas/modelo_producao_resumo_faseD.csv` (nunca de `modelo_producao.json` nem do `joblib`); estado do mês em destaque, probabilidades marcadas como indicativas, alertas A1 a A5 e os 4 textos fixos; modelo de 13 variáveis só como referência.
- [X] T090 [US6] `app/painel.py` (abas Métricas e variáveis e Drift): lista de variáveis e hiperparâmetros do modelo de produção (do resumo), métricas com aviso de leitura não independente, importâncias e a comparação das 4 variantes; drift das variáveis de produção.
- [X] T091 [US6] `app/painel.py` (aba nova "Contexto da família produtora"): último levantamento da Conab, chuva dos últimos 12 meses em Dom Basílio e Piatã contra o normal, alerta A5 (mostrando os 3 meses da janela de cada ponto e o aviso de janela incompleta, sem preencher), só dados regionais públicos. Se faltar arquivo, mostrar o script a rodar e parar a aba.
- [X] T092 [US6] `app/painel.py` (aba Limitações): modelo escolhido depois do teste (agora a variante com robusta), a Bahia com cerca de 7% da produção nacional, a estação de Piatã em pane no catálogo do INMET, teste de 33 linhas e previsões indicativas; trocar o item "só arábica no modelo principal".
- [X] T093 [US6] Verificação automática: `AppTest` com `len(a.exception) == 0`, `streamlit run app/painel.py` e `curl.exe http://localhost:8501/_stcore/health` devolvendo `ok`; encerrar o servidor pelo PID.
- [ ] T094 [AUTOR] [US6] Fazer as capturas `relatorio/figuras/25_painel_previsao_producao.png` e `26_painel_contexto_familia.png`. **BLOQUEIA**: T117 (item 13 e 16 do pacote).
- [X] T095 [US6] Rodar `python -m pytest -q` e a **VC**.
- [X] T096 [US6] REGISTRO: dados de entrada do `22`, as definições dos adendos 3.6 (a, b, c, d, e) e 3.7 (a, b, c, d, e) usadas e qualquer desvio no painel.
- [ ] T097 [AUTOR] [US6] **PARADA US6**: revisar a previsão de 2026-09, os alertas, o painel e as capturas; autorizar os commits.
- [X] T098 [US6] Commit `feat: add production forecast with alerts` (`src/22_prever_producao.py`, tabelas e `docs/saidas-faseD/saida_22*.txt`).
- [X] T099 [US6] Commit `feat: add family context tab to dashboard` (`app/painel.py`, `tests/test_painel.py` e capturas).

**Checkpoint**: painel verificado.

---

## Phase 9: User Story 7 — Atualização por acréscimo (P3, opcional)

**Goal**: recoletar fontes sem tocar no snapshot e prever o último mês completo.

**Independent Test**: os meses já usados continuam iguais e `revisoes_fontes.csv` lista as diferenças por fonte e coluna.

- [ ] T100 [AUTOR] [US7] Decidir se a US7 entra (opcional). Se não, pular para a Phase 10.
- [ ] T101 [US7] Testes da atualização (RED): meses já usados inalterados; revisões listadas por fonte e coluna.
- [ ] T102 [US7] Criar `src/23_atualizar_dados.py`: recoletar para `dados/brutos/atualizacao_AAAA-MM-DD/` sem tocar no snapshot (Pink Sheet continua baixada à mão); `revisoes_fontes.csv` com a maior diferença absoluta por fonte e coluna; `dataset_mensal_faseD_atualizado.csv` = linhas congeladas + meses novos; rodar o `22` no último mês completo; registrar acertos em meses depois de 2025-09 com alvo conhecido, com o aviso de amostra muito pequena. Mudança nos scripts `01` a `05` só com parâmetro opcional cujo padrão preserva o comportamento, provado pela reprodução dos 56 arquivos.
- [ ] T103 [US7] Rodar o `23`, os testes e a **VC**; REGISTRO.
- [ ] T104 [AUTOR] [US7] **PARADA US7**: revisar e autorizar o commit.
- [ ] T105 [US7] Commit `feat: add append-only data update` (só depois do OK em T104).

---

## Phase 10: User Story 8 — Testes, reprodução, documentação e pacote de retorno (P1)

**Goal**: verificar a fase inteira, provar que o que existia não mudou e entregar o pacote de retorno.

**Independent Test**: todos os testes passam; 56 e 3 hashes idênticos; duas rodadas das etapas novas, byte a byte iguais.

**Execução enxuta autorizada pelo autor:** US7 pulada; 277 testes passaram e duas rodadas locais isoladas, sem rede e sem cache INMET, produziram 26 arquivos idênticos. T111 permanece pendente da restauração do snapshot externo do autor (T110); as capturas da T094 também continuam pendentes.

- [ ] T106 [US8] Criar `tests/test_robustez_scripts.py` (FR-024, FR-025 e FR-027), sem tocar em `dados/` (usa `tmp_path` e `monkeypatch` nos caminhos do `config`): com `requests.get` e `socket.socket.connect` trocados por funções que falham o teste, `17 --offline` e `18 --offline` rodam sem chamar a rede (o `18 --offline` lê `dados/brutos/inmet/` primeiro e só extrai do ZIP do cache se o CSV faltar, e funciona com a pasta de cache ausente); as mensagens de erro de `17`, `18`, `19`, `21` e `22` não contêm caminho da máquina (regex contra `C:\`, `/Users/`, `/home/`, a raiz do projeto e a pasta do usuário); os CSV e JSON gravados pelos scripts novos abrem em UTF-8 sem BOM, com os acentos intactos.
- [X] T107 [US8] Procedimento (não é teste da suíte): calcular o SHA-256 de todos os arquivos de `dados/` e `relatorio/tabelas/` **antes**, rodar `python -m pytest -v` (informar o total: SC-D08, os 53 da Fase C sem mudança mais os novos, com a lista dos novos para o pacote, item 14) e calcular **depois**; as duas listas têm de ser iguais. Guardar a saída em `docs/saidas-faseD/saida_pytest_v.txt` e as duas listas de hashes em `docs/saidas-faseD/hashes_antes_pytest.txt` e `hashes_depois_pytest.txt`.
- [ ] T108 [US8] Commit `test: add tests for conab, bahia climate, production and alerts` (os testes transversais ainda não commitados, como `tests/test_robustez_scripts.py`; se não houver, registrar que os testes já entraram nos commits das histórias; caminhos explícitos).
- [X] T109 [US8] Conferir **SC-D01 e SC-D02** finais com o comando da T004: 56 arquivos da Fase C e 3 da Fase B idênticos a `docs/hashes-faseC.txt`; guardar a saída e os hashes antes e depois em `docs/saidas-faseD/saida_vc_final.txt` para o pacote (item 2).
- [ ] T110 [AUTOR] [US8] Guardar o novo snapshot de `dados/brutos/` (com Conab, INMET e NASA POWER da Bahia) fora do repositório, como em 2026-11-28, e avisar. **BLOQUEIA**: T111.
- [ ] T111 [US8] **BLOQUEADA POR T110.** SC-D09: restaurar o snapshot num checkout limpo, **sem a pasta de cache dos ZIPs do INMET**, e, sem baixar nada e sem rede, rodar `17 --offline`, `18 --offline`, `19`, `20`, `21` e `22`; guardar o SHA-256 das tabelas e figuras novas, de `dataset_mensal_faseD.csv`, de `politica_alertas_teste.csv` (e `politica_alertas_teste_final.csv`, se existir), de `modelo_producao_resumo_faseD.csv` e de `modelo_producao.joblib`; guardar as saídas de cada rodada em `docs/saidas-faseD/` (`saida_sc_d09_rodada1.txt` e `saida_sc_d09_rodada2.txt`, com as saídas dos scripts e a lista de hashes); rodar tudo de novo e comparar (byte a byte iguais; no `modelo_producao.json`, só `data_geracao` pode diferir e fica fora da comparação). Se o `modelo_producao.joblib` não for estável byte a byte, **explicar o motivo** no pacote (por exemplo, ordem de serialização), comparar as previsões nos 33 meses do teste e relatar como desvio.
- [X] T112 [US8] `git ls-files dados/brutos/conab`: só `boletins.csv` e `conab_levantamentos.csv`; nenhum PDF, nenhum `conab_extraido.csv` e nada de `relatorio/figuras/Claude outputs/` no Git.
- [X] T113 [US8] Atualizar `README.md` com a seção "Fase D": ordem dos scripts `17` a `22` (e `23`), política de alertas, modelo de produção e as ressalvas do painel.
- [ ] T114 [US8] REGISTRO final: SC-D01, SC-D02, SC-D03 e SC-D09; confirmar que todas as decisões e desvios da fase têm linha (ordem dos commits, `pdfplumber`, D2, adendos 3.6 e 3.7, `.gitignore` e `git add -f`, modelos fora do Git com resumo versionado, saídas em `docs/saidas-faseD/`, fallback do INMET, `21` em duas etapas, `politica_alertas_teste_final.csv`, decisão dos blocos, análise A1 a A11 e o incidente do `git reset --hard`).
- [ ] T115 [US8] **BLOQUEADA POR T038.** Criar `docs/pacote-de-retorno-faseD.md`, topo com as 3 ressalvas (toda métrica de teste é leitura não independente; o teste tem 33 linhas, cerca de 3 janelas independentes; as previsões são indicativas) e itens 1 a 6 (resumo por ponto da avaliação; SC-D01, SC-D02, SC-D03 e SC-D09 com hashes antes e depois; cópia de `docs/preregistro-faseD.md` com o hash e a data dos **três commits do pré-registro, `2fcd674`, `f32e310` e `884d5e1`**; cópia de `docs/mapa-fontes-conab.md`; `conab_levantamentos.csv` inteiro, `conab_validacao.csv`, revisões, datas aproximadas e plano B usado ou não; saídas completas dos scripts 17 e 18).
- [ ] T116 [US8] **BLOQUEADA POR T038.** No pacote, itens 7 a 12 (clima da Bahia: pontos, células iguais, completude e validação; saída do 19; saída do 20 e as tabelas da seção 6.4; saída completa do 21 com notas, comparação, decisão, coeficientes, importâncias, sinais e erros; saída do 22 para 2026-09; política de alertas nos 33 meses do teste, com acertos, erros e "sem indicação"). Números só de saídas reais.
- [ ] T117 [US8] **BLOQUEADA POR T094.** No pacote, itens 13 a 16 (painel: abas, textos dos alertas e dos avisos, verificação e capturas; testes: comando, total e lista dos novos; tabelas novas com 4 casas decimais; figuras 20 a 26).
- [ ] T118 [US8] No pacote, item 17: respostas para as seções do relatório 1.5 (H1, H5 e H8 com o resultado), 2.1, 2.2 (dicionário das colunas novas), 2.3 (lacunas do INMET, revisões da Conab, datas aproximadas), 2.4, 3.2, 3.3, 4.2, 4.3, 5.1, 5.2, 5.3, 6.1, 6.2 (apoio à família), 6.4, 6.5 e Apêndice A (scripts, testes e dependências da Fase D, com o `pdfplumber`).
- [ ] T119 [US8] No pacote, itens 18 a 21: decisões, desvios e limitações (do `docs/registro-de-correcoes.md`); commits da Fase D (a ordem real, com o pré-registro `2fcd674` antes de `2e3481f`, e os adendos `f32e310` e `884d5e1`); versões das bibliotecas; dúvidas pendentes para o chat de metodologia e relatório.
- [ ] T120 [US8] Conferir o pacote contra os 21 itens da seção 9 e a checklist da seção 8 do prompt (marcar cada item com a evidência); SC-D10 e SC-D12.
- [ ] T121 [AUTOR] [US8] **PARADA FINAL**: revisar o pacote de retorno e o README; autorizar o commit.
- [ ] T122 [US8] Commit `docs: update README and add phase D return package` (só depois do OK em T121).

---

## Dependências e ordem de execução

### Entre fases

- **Phase 1 → Phase 2 → histórias.** T003 (autor) é o item de maior prazo: pedir já.
- **US1 e US2** dependem só do Foundational e de T002 (para o commit) e não usam dado novo. A US2 estende o `21` criado na US1 (T022 depende de T008 a T010 e do modelo gravado em T009).
- **US3** depende de T003 para rodar (T036 a T039), mas T029 a T035 podem ser feitos antes.
- **US4** não depende de US3 nem do autor (exceto o fallback T054); pode andar enquanto T038 não termina.
- **US5** depende de US3 conferida (T038) e de US4; US6 depende de US5; US7 (opcional) depende de US6; US8 depende de tudo.

### Tarefas do autor e o que elas bloqueiam

| Tarefa | O que bloqueia |
|---|---|
| T002 (commit dos documentos do plano; **concluída**) | T017 e todo commit de história |
| T003 (boletins.csv) | T036, T037, T038, T039 |
| T038 (conferir `conab_levantamentos.csv`) | T039, T040, T042, T061 a T067, T072 a T076, T085 a T088, T115, T116 |
| T054 (ZIPs do INMET, só se o download falhar) | T055, T056 |
| T094 (capturas 25 e 26) | T117 |
| T110 (snapshot novo) | T111 |
| PARADAS T016, T027, T043, T059, T068, T080, T097, T104, T121 | o commit da história e a história seguinte |

### Dentro de cada história

Testes (RED) → config → módulos → scripts → execução → pytest e VC → REGISTRO → PARADA → commit.

### Paralelo

- US1: T006, T007 e T011 (arquivos diferentes).
- US2: T018 e T019.
- US3: T029 e T030 (e, enquanto o autor confere, a US4 inteira).
- US5: T069 e T070.
- US8: T106 (T107 só depois dele).

### Exemplo de paralelismo (US1)

```text
T006  tests/test_producao.py          (RED)
T007  src/config.py                   (constantes de produção)
T011  contracts/interfaces.md         (--somente-r)
```

## Estratégia de implementação

1. **MVP**: Phase 1, Phase 2, US1 e US2 (entregáveis que não dependem de dado novo). Parar nas PARADAS T016 e T027.
2. Em paralelo, o autor monta `boletins.csv` (T003); o agente segue com US3 (código) e US4.
3. Só com a Conab conferida (T038) entram o dataset, a análise exploratória e a avaliação dos blocos (US5), com a PARADA parcial T068 **antes** de qualquer avaliação com o alvo.
4. US6 (previsão e painel), US7 opcional e fechamento (US8).
5. Cada commit segue a seção 7 do prompt, só depois do OK do autor.

## Notas

- O pré-registro (`docs/preregistro-faseD.md`, 3.1 a 3.5, adendo 3.6 e adendo 3.7) não muda; nenhuma regra, limiar ou definição é alterada depois de ver resultado com o alvo.
- Nenhuma dependência nova além do `pdfplumber`; o plano B da Conab exige aprovação explícita.
- Nenhum arquivo da Fase A a C é sobrescrito; a Fase D só acrescenta.
- Toda métrica de teste da Fase D é "leitura não independente" e nenhuma decisão usa o teste.
