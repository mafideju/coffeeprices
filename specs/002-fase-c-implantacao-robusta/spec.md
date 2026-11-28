# Feature Specification: Fase C — métricas completas, diagnóstico, robusta, implantação e testes

**Feature Branch**: `002-fase-c-implantacao-robusta`

**Created**: 2026-11-28

**Status**: Draft

**Input**: Fase C do projeto `cafe-ml`: completar o que o modelo oficial do relatório final da disciplina (CRISP-DM, etapas 1 a 6) exige e ainda não existe (métricas completas, diagnóstico de overfitting, análise de erros, implantação e monitoramento) e testar a limitação do blend arábica e conilon com o preço internacional do robusta.

## Contexto

O projeto prevê a variação acumulada do IPCA do café moído nos 12 meses seguintes. As Fases A (coleta e EDA) e B (modelagem e avaliação, scripts 08 a 11) estão concluídas, com 8 modelos congelados (4 de classificação e 4 de regressão), 13 variáveis explicativas, treino de 72 linhas (2016-01 a 2021-12), intervalo de segurança de 12 meses (2022) e teste de 33 linhas (2023-01 a 2025-09). O relatório apontou uma limitação: o café moído vendido no Brasil é, em geral, um blend de arábica e conilon, e o projeto usou só o arábica. A Fase C está sob a constituição v1.2.0: sem recoleta de dados das APIs, sem retreino com mudança de configuração, sem simular ou inventar dados, e com o modelo final (Random Forest de classificação, `rf_classificacao`) escolhido pelo autor depois da avaliação no teste, informação que deve constar de toda descrição dele.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reprodutibilidade da Fase B confirmada (Priority: P1)

O autor quer rodar de novo as etapas 06, 08, 09 e 10 com os dados já existentes e confirmar que as métricas da Fase B se repetem exatamente, antes de qualquer trabalho novo.

**Why this priority**: tudo na Fase C parte dos modelos congelados da Fase B. Se os números não reproduzirem, nada do que vem depois é comparável.

**Independent Test**: executar as quatro etapas e comparar as métricas impressas e gravadas com os valores esperados abaixo, sem rodar nenhum script novo.

**Acceptance Scenarios**:

1. **Given** os dados já presentes em `dados/brutos/`, **When** as etapas 06, 08, 09 e 10 são executadas de novo, **Then** o macro-F1 no teste é 0,4107 (maioria), 0,2993 (persistência do sinal), 0,4995 (logística) e 0,5227 (RF de classificação).
2. **Given** a mesma execução, **When** as métricas são lidas, **Then** a acurácia balanceada é 0,5000, 0,2891, 0,5043 e 0,5261 para os mesmos 4 modelos, e o RMSE é 35,0413 (média), 55,8725 (persistência), 37,9301 (Ridge) e 38,4511 (RF de regressão).
3. **Given** qualquer diferença em relação a esses valores, **When** ela é detectada, **Then** o trabalho para e a diferença é mostrada ao autor, sem seguir para as demais histórias.
4. **Given** as tabelas de `relatorio/tabelas/` versionadas no Git e a árvore limpa antes da reexecução, **When** as etapas 06, 08, 09 e 10 terminam, **Then** `git status --short relatorio` não lista nenhuma tabela (regravadas byte a byte iguais); se listar, a reprodução não foi exata e o trabalho para. Figuras (`.png`) que aparecerem são abertas e comparadas visualmente com a versão anterior; diferença só interna do arquivo, sem mudança visível, não é problema.

---

### User Story 2 - Métricas completas do modelo oficial (Priority: P1)

O autor quer a tabela de métricas do modelo oficial (acurácia, precisão, recall, F1 e AUC-ROC) para os 4 modelos de classificação, ao lado das métricas de decisão, para preencher a seção 5.1 do relatório.

**Why this priority**: é a exigência direta do modelo oficial do relatório final e a base para as histórias de diagnóstico e de análise de erros.

**Independent Test**: gerar a tabela e conferir os valores de acurácia e de F1 da classe alta contra os números calculados das matrizes de confusão da Fase B.

**Acceptance Scenarios**:

1. **Given** os modelos congelados da Fase B, **When** o teste é lido para as métricas complementares, **Then** a tabela traz, para cada um dos 4 modelos de classificação, acurácia, precisão, recall e F1 por classe (alta e queda), macro-F1, acurácia balanceada e a matriz de confusão (VN, FP, FN, VP).
2. **Given** a tabela, **When** a acurácia é conferida, **Then** ela vale 0,6970 (maioria), 0,3636 (persistência), 0,5455 (logística) e 0,5758 (RF), e o F1 da classe alta vale 0,8214, 0,5116, 0,6512 e 0,6818, na mesma ordem.
3. **Given** a tabela, **When** o AUC-ROC é lido, **Then** existe valor para a logística e para o RF (que produzem probabilidade) e consta "n/d" para os dois baselines.
4. **Given** a tabela, **When** ela é apresentada (impressa pelo script e repetida no painel e no pacote de retorno), **Then** vem acompanhada da ressalva "A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda." e de que as métricas complementares não mudam nenhuma decisão de modelagem.
5. **Given** os resultados, **When** as figuras são geradas, **Then** existe uma curva ROC da logística e do RF.

---

### User Story 3 - Diagnóstico de overfitting e underfitting (Priority: P2)

O autor quer comparar o desempenho no treino, na validação cruzada e no teste de cada modelo, para escrever o diagnóstico de overfitting e underfitting (seção 4.3).

**Why this priority**: é uma seção obrigatória do modelo oficial, mas depende só de modelos e notas já existentes.

**Independent Test**: gerar a tabela de diagnóstico e verificar que ela cobre os 8 modelos (20 linhas na tabela longa: 4 de classificação × 3 métricas e 4 de regressão × 2 métricas), com as três medidas e a diferença treino menos teste.

**Acceptance Scenarios**:

1. **Given** os 8 modelos congelados, **When** o diagnóstico é gerado, **Then** cada modelo tem a métrica no treino (modelo final ajustado nas 72 linhas, com previsão nas mesmas 72), na validação cruzada (nota agrupada da configuração escolhida, já registrada na Fase B) e no teste.
2. **Given** um modelo de classificação, **When** sua linha é lida, **Then** traz macro-F1, acurácia balanceada e acurácia nas três etapas; para um modelo de regressão, traz RMSE e MAE.
3. **Given** cada linha, **When** ela é lida, **Then** há uma coluna com a diferença treino menos teste.

---

### User Story 4 - Análise de erros do Random Forest (Priority: P2)

O autor quer a lista dos meses em que o modelo final errou, com o tipo de erro e a variação real, para a análise de erros (seção 5.3).

**Why this priority**: explica onde e por que o modelo final falha, o que sustenta a discussão do relatório.

**Independent Test**: gerar a tabela por mês e o resumo, e conferir que as 33 linhas do teste aparecem e que as contagens por tipo batem com a matriz de confusão do RF.

**Acceptance Scenarios**:

1. **Given** o RF de classificação final, **When** a análise é gerada, **Then** há uma linha por mês do teste (33), com a classe real, a prevista, a probabilidade de alta, a variação acumulada real em 12 meses e o tipo (VP, VN, FP ou FN).
2. **Given** a tabela por mês, **When** o resumo é gerado, **Then** há contagem por ano (2023, 2024 e 2025) e por tipo de erro, com a média e o máximo da variação acumulada real nos meses errados.
3. **Given** a logística, **When** a mesma contagem é gerada, **Then** ela aparece ao lado da do RF, para comparação.

---

### User Story 5 - O robusta acrescenta algo ao arábica? (Priority: P2)

O autor quer saber se o preço internacional do robusta (proxy do conilon) acrescenta algo ao arábica, por meio da correlação entre os dois e de uma variante do modelo com robusta, para responder à dúvida do blend (seções 5.2 e 6.5).

**Why this priority**: responde à principal limitação apontada no relatório, mas o resultado não muda o modelo final.

**Independent Test**: ler a coluna do robusta, gerar as correlações e treinar a variante, conferindo que o dataset anterior permanece idêntico e que a tabela lado a lado existe.

**Acceptance Scenarios**:

1. **Given** a planilha de preços internacionais já baixada, **When** a coluna "Coffee, Robusta" é lida, **Then** a série do robusta é gravada em arquivo próprio, sem alterar o arquivo do arábica, e o dataset mensal ganha o nível do robusta e as variações de 3, 6 e 12 meses.
2. **Given** o dataset antes da mudança, **When** ele é comparado com uma cópia de segurança feita antes, **Then** todas as colunas que já existiam continuam idênticas.
3. **Given** as duas séries, **When** a correlação entre arábica e robusta é calculada, **Then** há valores para níveis, variação de 6 meses e variação de 12 meses, no treino (2016-01 a 2021-12) e em todo o período.
4. **Given** as 13 variáveis do modelo principal mais as variações de 6 e 12 meses do robusta, **When** a variante é treinada com o mesmo protocolo da Fase B (mesma validação cruzada, grades, pesos, semente e tolerâncias), **Then** os modelos são salvos em arquivo separado dos da Fase B.
5. **Given** as duas versões, **When** a comparação é gerada, **Then** uma tabela lado a lado mostra, por modelo, a nota agrupada na validação cruzada e as métricas no teste da versão base contra a versão com robusta.
6. **Given** qualquer resultado da variante (melhor, igual ou pior), **When** ele é relatado, **Then** é apresentado como está e não substitui o modelo final nem as 13 variáveis do modelo principal.

---

### User Story 6 - Previsão em lote com controle de drift (Priority: P3)

O autor quer um script de previsão em lote com um controle básico de mudança nos dados (drift), para as seções 6.1 e 6.4.

**Why this priority**: é a parte de implantação e monitoramento do modelo oficial; depende das histórias anteriores estarem estáveis.

**Independent Test**: executar o script sem argumentos e conferir o mês escolhido, a classe e a probabilidade, a previsão da logística e a lista de alertas de drift.

**Acceptance Scenarios**:

1. **Given** nenhum mês informado, **When** o script é executado, **Then** usa o último mês em que as 13 variáveis estão todas disponíveis.
2. **Given** um mês válido, **When** o script é executado, **Then** grava a classe prevista e a probabilidade de alta do RF de classificação final, mais a previsão da logística para comparação, todas marcadas como indicativas.
3. **Given** o mês escolhido, **When** o controle de drift é feito, **Then** o z-score de cada uma das 13 variáveis é calculado em relação à média e ao desvio do treino, e uma variável com módulo do z-score acima de 3 gera alerta.
4. **Given** um mês sem as 13 variáveis completas, **When** ele é pedido explicitamente, **Then** o script avisa o motivo e não inventa valores.

---

### User Story 7 - Painel de leitura (Priority: P3)

O autor quer um painel simples, só de leitura, que mostre os resultados do projeto sem treinar nada.

**Why this priority**: entrega visual da implantação (seção 6.1), mas depende de todas as saídas anteriores.

**Independent Test**: abrir o painel e conferir as seis áreas descritas, sem erro e sem que nenhum modelo seja treinado.

**Acceptance Scenarios**:

1. **Given** as saídas da Fase C já geradas, **When** o painel é aberto, **Then** abre sem erro e mostra: (a) a série do IPCA do café moído e da variação em 12 meses; (b) a previsão do último mês com classe, probabilidade e aviso de resultado indicativo; (c) a tabela de métricas completas e a matriz de confusão do RF; (d) a importância das variáveis; (e) os alertas de drift; (f) as limitações em texto curto.
2. **Given** o painel aberto, **When** o usuário o utiliza, **Then** nada é treinado nem gravado.
3. **Given** uma saída ausente, **When** o painel é aberto, **Then** mostra mensagem clara de qual etapa executar antes, em vez de falhar.

---

### User Story 8 - Testes automáticos e documentação de reprodução (Priority: P3)

O autor quer testes automáticos simples e a documentação de reprodução atualizada, para afirmar no relatório que o projeto é reprodutível e testável.

**Why this priority**: fecha a fase e sustenta a afirmação do relatório, mas só faz sentido depois do restante.

**Independent Test**: a partir do snapshot preservado de `dados/brutos/`, executar os scripts 05 em diante reproduz as tabelas de `relatorio/tabelas/` byte a byte (prova: `git status --short relatorio` vazio); executar os testes. Seguir o README do zero, com recoleta pelos scripts 01 a 04, reproduz o método, mas os números podem diferir, porque as fontes trazem meses novos e podem revisar valores.

**Acceptance Scenarios**:

1. **Given** os dados preparados, **When** os testes são executados, **Then** verificam a divisão temporal (72 e 33 linhas, intervalo de 12 meses e nenhuma data em comum entre treino e teste) e passam.
2. **Given** as 13 variáveis do modelo, **When** os testes são executados, **Then** verificam a ausência de vazamento (ONI com defasagem mínima de 2 meses e nenhuma variável com dado posterior ao mês) e passam.
3. **Given** as saídas da Fase B e da Fase C, **When** os testes são executados, **Then** reproduzem as métricas da User Story 1 e as da User Story 2 com tolerância de 1e-4.
4. **Given** um arquivo de dados ou de tabela ausente, **When** os testes dependem dele, **Then** falham com uma destas mensagens (sem caminho absoluto da máquina), e um teste confere os três formatos usando uma pasta temporária, sem mover, renomear ou apagar arquivos reais de `dados/`:
   - arquivo gerado pelos scripts 01 a 04 (`ipca_cafe_moido.csv`, `cambio.csv`, `clima_regioes.csv`, `oni.csv`): "`<arquivo>` não encontrado: restaure o snapshot de `dados/brutos/` (README, seção Reprodução). Recoletar com o script 0N traz meses novos e pode mudar os números do relatório.";
   - `arabica.csv` e `robusta.csv`: "`<arquivo>` não encontrado: rode o script 05 (lê a planilha local do Banco Mundial).";
   - arquivo de `dados/processados/` (e tabela de `relatorio/tabelas/`): "`<arquivo>` não encontrado: rode o script NN."
5. **Given** a documentação, **When** o README é lido, **Then** traz o passo a passo das etapas 01 a 16, uma seção "Reprodução" que explica as duas situações (snapshot preservado de `dados/brutos/`: números idênticos; recoleta pelos scripts 01 a 04: mesmo método, números que podem diferir), o uso do painel e a execução dos testes, e o repositório tem licença MIT (autor Marcio Rodrigues, 2026), arquivo de versões fixas gerado do ambiente, arquivo de dependências de desenvolvimento e o pacote de retorno em `docs/pacote-de-retorno-faseC.md`.

---

### Edge Cases

- Qualquer métrica da User Story 1 diferir dos valores esperados: parar e mostrar a diferença; nada novo é executado.
- A coluna "Coffee, Robusta" ter células vazias ou formato diferente do arábica: descrever e registrar, sem preencher com valores inventados.
- O robusta ter menos meses com as variações de 6 e 12 meses no início da série: linhas sem valor ficam ausentes e a variante usa o mesmo recorte de linhas válidas, informando quantas sobraram.
- O AUC-ROC não ser definido (uma só classe no conjunto avaliado): informar "n/d" com o motivo.
- Um mês do último dado ter variável fora do treino por mais de 3 desvios: alerta, mas a previsão continua indicativa.
- O último mês completo ter só as 13 variáveis (sem alvo): a previsão é feita, sem comparação com o real.
- Nova execução dos scripts: as tabelas devem sair idênticas (sementes fixas).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001** (RF-01): Antes de qualquer script novo, rodar de novo as etapas 06, 08, 09 e 10 com os dados já existentes MUST reproduzir exatamente as métricas da Fase B (valores da User Story 1). Qualquer diferença MUST parar o trabalho e ser mostrada ao autor.
- **FR-002** (RF-02): O sistema MUST gerar, para os 4 modelos de classificação no teste, acurácia, precisão, recall e F1 por classe, macro-F1, acurácia balanceada, VN, FP, FN, VP e AUC-ROC (logística e RF; baselines "n/d"), com as conferências de acurácia e F1 da classe alta da User Story 2, calculadas das matrizes de confusão da Fase B, e uma curva ROC da logística e do RF. O script MUST imprimir a ressalva sobre a acurácia simples (User Story 2, cenário 4).
- **FR-003** (RF-03): O sistema MUST gerar o diagnóstico de overfitting para os 8 modelos (treino, validação cruzada e teste, com a diferença treino menos teste), com macro-F1, acurácia balanceada e acurácia na classificação e RMSE e MAE na regressão.
- **FR-004** (RF-04): O sistema MUST gerar a análise de erros do RF de classificação (uma linha por mês do teste, resumo por ano e por tipo de erro, com média e máximo da variação real nos meses errados) e a mesma contagem para a logística.
- **FR-005** (RF-05): O sistema MUST ler a coluna "Coffee, Robusta" da mesma planilha de preços internacionais já usada para o arábica, sem novo download, gravar a série do robusta sem alterar a do arábica, criar o nível do robusta e suas variações de 3, 6 e 12 meses no dataset, manter idênticas todas as colunas que já existiam (comparação com cópia de segurança) e calcular a correlação entre arábica e robusta (níveis, variação de 6 meses e de 12 meses) no treino e em todo o período.
- **FR-006** (RF-06): O sistema MUST treinar a variante com as 13 variáveis mais as variações de 6 e 12 meses do robusta, com o mesmo protocolo da Fase B, salvar os modelos em arquivo separado e gerar a tabela lado a lado (versão base contra versão com robusta). A variante MUST NOT substituir o modelo final.
- **FR-007** (RF-07): O sistema MUST fornecer a previsão em lote do mês pedido (padrão: último mês com as 13 variáveis), com a classe e a probabilidade de alta do RF final e a previsão da logística, marcadas como indicativas, e o controle de drift por z-score em relação ao treino, com alerta quando o módulo for maior que 3.
- **FR-008** (RF-08): O sistema MUST oferecer um painel de leitura (`app/painel.py`, executado com `streamlit run app/painel.py`) com as seis áreas da User Story 7, sem treinar nada.
- **FR-009** (RF-09): O projeto MUST ter testes automáticos em `tests/`, em quatro arquivos mais um `conftest.py` de apoio: `test_divisao_temporal.py` (divisão temporal), `test_sem_vazamento.py` (ausência de vazamento), `test_reproducao_metricas.py` (reprodução das métricas das User Stories 1 e 2, com tolerância de 1e-4) e `test_arquivos_ausentes.py` (mensagem de arquivo ausente, com pasta temporária). O `conftest.py` concentra o aviso de arquivo ausente. Nenhum teste move, renomeia ou apaga arquivos reais de `dados/`.
- **FR-010** (RF-10): O projeto MUST ter README atualizado (etapas 01 a 16, seção "Reprodução" com as duas situações da User Story 8, painel e testes), `LICENSE` (MIT, Marcio Rodrigues, 2026), `requirements-lock.txt` gerado do ambiente com `pip freeze`, `requirements-dev.txt` com pytest e `docs/pacote-de-retorno-faseC.md`.
- **FR-011**: Todas as tabelas MUST ser gravadas em `relatorio/tabelas/` e as figuras numeradas a partir de `13_` em `relatorio/figuras/`.
- **FR-012**: Nenhum modelo da Fase B MUST ser retreinado com mudança de configuração, e nenhuma leitura adicional do teste pode alterar variáveis, grades, pesos ou hiperparâmetros (constituição v1.2.0, Princípio III).
- **FR-013**: O sistema MUST NOT recoletar dados das APIs nem inventar valores; a única leitura nova é a coluna do robusta (constituição v1.2.0, Additional Constraints).
- **FR-014**: Toda descrição do modelo final (painel, README e pacote de retorno) MUST informar que a escolha do RF foi posterior à avaliação no teste e que a validação cruzada favoreceu a regressão logística (macro-F1 agrupado 0,7778 contra 0,5982).
- **FR-015**: As previsões MUST ser identificadas como indicativas e os resultados do teste (33 linhas, cerca de 3 janelas independentes) MUST ser relatados com a ressalva de amostra pequena (no painel, na aba Limitações, e no pacote de retorno).
- **FR-016**: Cada correção ou decisão relevante MUST ser registrada em `docs/registro-de-correcoes.md`, com commit próprio no padrão Conventional Commits (descrição em inglês).

### Key Entities

- **Modelo congelado**: um dos 8 modelos da Fase B (4 de classificação e 4 de regressão), com configuração escolhida, nota na validação cruzada e métricas no teste.
- **Tabela de métricas completas**: por modelo de classificação, métricas de decisão e complementares, matriz de confusão e AUC-ROC.
- **Linha de diagnóstico**: por modelo, métrica no treino, na validação cruzada e no teste, e a diferença treino menos teste.
- **Registro de erro mensal**: por mês do teste, classe real e prevista, probabilidade de alta, variação acumulada real e tipo (VP, VN, FP, FN).
- **Série do robusta**: preço mensal internacional do robusta e suas variações de 3, 6 e 12 meses.
- **Variante com robusta**: conjunto de modelos treinados com 15 variáveis (13 + 2), guardado separadamente.
- **Previsão indicativa**: classe e probabilidade de alta de um mês, do RF final e da logística, com alertas de drift.
- **Alerta de drift**: variável e mês em que o módulo do z-score em relação ao treino supera 3.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: As 12 métricas de referência da Fase B (macro-F1, acurácia balanceada e RMSE dos modelos) são reproduzidas com diferença menor que 1e-4 antes de qualquer script novo.
- **SC-002**: A tabela de métricas completas cobre os 4 modelos de classificação, e as 8 conferências de acurácia e de F1 da classe alta batem com os valores esperados, com tolerância de 1e-4.
- **SC-003**: O diagnóstico de overfitting cobre 100% dos 8 modelos, com as três medidas e a diferença treino menos teste preenchidas.
- **SC-004**: A análise de erros cobre os 33 meses do teste, e a soma das contagens por tipo (VP, VN, FP, FN) é 33 para cada um dos dois modelos.
- **SC-005**: Depois da adição do robusta, 100% das colunas do dataset que já existiam permanecem idênticas à cópia de segurança.
- **SC-006**: A tabela lado a lado cobre todos os modelos da variante, e o resultado é relatado como está, inclusive se for pior ou igual ao da versão base.
- **SC-007**: A previsão em lote, sem argumentos, termina com classe, probabilidade e lista de alertas de drift em menos de 1 minuto em um computador comum.
- **SC-008**: O painel abre sem erro e mostra as seis áreas pedidas.
- **SC-009**: Todos os testes automáticos passam.
- **SC-010**: Duas execuções seguidas das etapas da Fase C produzem tabelas idênticas.
- **SC-011**: A partir do snapshot preservado de `dados/brutos/`, executar os scripts 05 em diante reproduz as tabelas de `relatorio/tabelas/` byte a byte (prova: `git status --short relatorio` vazio). Seguir o README do zero, com recoleta pelos scripts 01 a 04, reproduz o método, mas os números podem diferir, porque as fontes trazem meses novos e podem revisar valores.

## Assumptions

- Definição: **snapshot de dados: cópia da pasta `dados/brutos/` de 2026-11-28, guardada pelo autor fora do repositório**. É o ponto de partida da reprodução (SC-011); o autor também guarda, fora do repositório, a cópia de toda a pasta `dados/` (`..\backup_dados_2026-11-28.zip`).
- Os dados em `dados/brutos/` (retrato até 2026-09) são usados como estão; nada é recoletado, para manter os números comparáveis ao relatório parcial.
- As leituras adicionais do teste desta fase (reexecução da etapa 10, métricas complementares, diagnóstico e análise de erros) são permitidas pela constituição v1.2.0 porque tratam dos mesmos modelos congelados da Fase B.
- A mudança da etapa 06 para incluir o robusta só é feita depois da confirmação da User Story 1, e só acrescenta colunas; as 13 variáveis do modelo principal não mudam.
- O robusta do Pink Sheet (preço internacional em USD) é usado como proxy do conilon e não representa o blend vendido ao consumidor brasileiro.
- Os classificadores com probabilidade são a logística e o RF de classificação; baselines não têm AUC-ROC.
- A numeração dos novos scripts continua a partir do 12, até o 16, conforme o passo a passo de 01 a 16 do README.
- O último mês com as 13 variáveis completas é 2026-09, e não há alvo para os 12 últimos meses do dataset, então a previsão é indicativa e não pode ser comparada com o real.
- O painel roda só no computador do autor; hospedagem na internet, API web, redes neurais, recoleta de dados, mudança das 13 variáveis e mudança de grades ou hiperparâmetros estão fora de escopo.
- `streamlit` e `pytest` são as únicas dependências novas permitidas, com `pytest` em `requirements-dev.txt`. A aprovação do `streamlit` cobre as dependências indiretas dele (altair, pyarrow, pydeck, protobuf e outras), que aparecem só no `requirements-lock.txt` e estão registradas em `docs/registro-de-correcoes.md`.
