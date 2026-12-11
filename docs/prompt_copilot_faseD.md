# Prompt para o GitHub Copilot (modo agente): Fase D, revisão após a avaliação do relatório final

Projeto Café do Autista, repositório `coffeeprices`. Guarde este arquivo como `docs/prompt_copilot_faseD.md` e não o altere depois: ele é o registro histórico das instruções da Fase D, como o `docs/prompt_copilot_faseC.md`.

Mensagem de abertura sugerida no chat do Copilot:

> Leia `docs/prompt_copilot_faseD.md` inteiro e siga a seção 0. Não invente números: tudo o que for para o pacote de retorno sai de saída real de script ou de teste.

---

## 0. Como usar

1. Leia, nesta ordem: este arquivo; a constituição do Spec Kit (`.specify/memory/constitution.md`, v1.2.0); `docs/pacote-de-retorno-faseC.md`; `docs/registro-de-correcoes.md`; `src/config.py`; `README.md`.
2. Faça a verificação de partida (seção 2, regra 2) antes de qualquer mudança.
3. Siga o Spec Kit nesta ordem: `/speckit.constitution` (emenda da seção 4), `/speckit.specify` (seção 5), `/speckit.plan` (seção 6), `/speckit.tasks`, `/speckit.analyze`, `/speckit.implement`. Pasta da especificação: `specs/003-fase-d-conab-clima-producao/`.
4. O pré-registro (seção 3) entra em commit próprio **antes** de qualquer cálculo que envolva o alvo.
5. Pare e pergunte ao autor nos casos da seção 10. Não decida sozinho.
6. No fim, gere `docs/pacote-de-retorno-faseD.md` com a estrutura da seção 9.

---

## 1. Contexto

### 1.1 Pontos de melhoria da avaliação do relatório final

1. Mapear e incorporar dados oficiais de safra da Conab (hipóteses H1 e H5).
2. Expandir a coleta de variáveis climáticas para estações no semiárido baiano (Dom Basílio e Chapada Diamantina).
3. Adotar a variante com café robusta (Fase C) como pipeline principal de produção.
4. Manter alertas conservadores no painel para apoio à família.

### 1.2 Onde o projeto está (fim da Fase C, 2026-11-28)

- Constituição v1.2.0; 53 testes pytest passando.
- Reprodução: a partir do snapshot de `dados/brutos/` de 2026-11-28, os scripts 05 a 16 deixam os 56 arquivos de `dados/` e `relatorio/` (tabelas e figuras) com hash idêntico.
- Modelo final da Fase C: `rf_classificacao` com 13 variáveis (`config.FEATURES_MODELO`), escolhido depois do teste; a validação cruzada favorecia a logística (macro-F1 agrupado 0,7778 contra 0,5982).
- Variante com robusta (15 variáveis, `config.FEATURES_MODELO_ROBUSTA`, `modelos_treinados_robusta.joblib`), números a reproduzir:
  - nota agrupada de CV: RF de classificação 0,6453 (`max_depth` 2, `min_samples_leaf` 5); logística 0,7498 (C = 0,1); Ridge 31,2784 (alpha 100); RF de regressão 34,6379 (`max_depth` 2, `min_samples_leaf` 10);
  - teste: RF macro-F1 0,6330, acurácia balanceada 0,6478, acurácia 0,6667, F1 da alta 0,7442, AUC-ROC 0,7391; logística macro-F1 0,5662, AUC-ROC 0,6957; RMSE do RF de regressão 27,3014 e do Ridge 32,2740.
- Previsão em lote de 2026-09 (script 16, modelo de 13 variáveis): queda; probabilidade de alta 0,1638 (RF) e 0,0162 (logística); 0 alertas de drift (maior |z| = 1,84).
- Painel só leitura (`app/painel.py`), abas Previsão, Métricas e variáveis, Drift e Limitações.
- H1 (safra) e H5 (bienalidade) não foram testadas, porque a Conab não foi coletada.
- Clima: média simples de 4 pontos do NASA POWER (Varginha, Patrocínio, Franca, Linhares); anomalia de cada mês em relação à média do mesmo mês em 2015 a 2022; defasagens de 3 e 6 meses no modelo (`chuva_anom_l3`, `chuva_anom_l6`, `tempmin_anom_l3`, `tempmin_anom_l6`). O semiárido baiano não está representado.

### 1.3 O que a Fase D entrega

| Ponto da avaliação | Entrega | História |
|---|---|---|
| 3 | A variante com robusta vira o modelo de produção; o modelo de 13 variáveis fica como referência histórica | US1 |
| 4 | Política de alertas conservadores (o painel se abstém quando o sinal é fraco) e aba de contexto para a família produtora | US2, US6 |
| 1 | Mapa das fontes da Conab; tabela por levantamento com data de divulgação; H1 e H5 testadas | US3 |
| 2 | Clima de Dom Basílio e da Chapada Diamantina (NASA POWER e estações do INMET); H8 testada | US4 |
| 1 e 2 | Avaliação dos blocos novos com regra pré-registrada | US5 |
| (opcional) | Atualização dos dados só por acréscimo e previsão do último mês | US7 |
| todos | Testes, reprodução, documentação e pacote de retorno | US8 |

---

## 2. Regras invioláveis

1. **Só dados reais.** Nenhum número é estimado, completado ou inventado. Valor que não existir fica ausente e é relatado.
2. **Verificação de partida.** Antes de qualquer mudança: rodar `python -m pytest -v` (53 testes passando) e gravar em `docs/hashes-faseC.txt` o SHA-256 dos 56 arquivos da reprodução da Fase C. No fim da Fase D, conferir de novo: os 56 continuam idênticos.
3. **Nada existente é sobrescrito.** `dataset_mensal.csv`, os scripts 01 a 16 e as saídas deles não mudam. `config.py` recebe só acréscimos. `app/painel.py` e o README podem mudar, porque não são saídas da reprodução. Tudo da Fase D é acréscimo: scripts 17 em diante, arquivos e tabelas novos.
4. **Mesmo protocolo da Fase B.** Treino 2016-01 a 2021-12 (72 linhas), 2022 fora (intervalo de 12 meses), teste 2023-01 a 2025-09 (33 linhas); `TimeSeriesSplit(n_splits=3, test_size=12, gap=12)`; as mesmas grades de `config.py`; `StandardScaler` no `Pipeline`; `class_weight="balanced"` nos classificadores; semente 42; desempate pela configuração mais simples dentro de 0,03 (macro-F1) ou 3% (RMSE).
5. **O teste já foi lido nas Fases B e C.** Na Fase D nenhuma decisão usa o teste. Toda métrica de teste nova sai marcada como "leitura não independente".
6. **Pré-registro antes dos resultados** (seção 3), em commit próprio.
7. **Sem vazamento.** A variável do mês _t_ só usa informação publicada até o último dia de _t_. Para a Conab vale a data de divulgação do levantamento, não a data impressa no rodapé do boletim.
8. **Dependência nova só com aprovação do autor.** O `pdfplumber` só entra se o autor aprovar; sem ele, a tabela da Conab é transcrita à mão e conferida.
9. **Acentos.** Gravar arquivos com a ferramenta de arquivos ou com `PYTHONUTF8=1` (lição registrada na Fase C).
10. **Painel só leitura.** Nenhuma tela ou mensagem recomenda comprar, vender, segurar ou estocar. O painel não mostra nenhum dado da propriedade da família, só dados regionais públicos.
11. **Mensagens de erro sem caminho da máquina**, como na Fase C.

---

## 3. Pré-registro

Gravar em `docs/preregistro-faseD.md` e commitar antes de qualquer cálculo com o alvo. O pacote de retorno informa o hash e a data desse commit.

### 3.1 Hipóteses

- **H1 (safra, agora com dados da Conab).** Quando o levantamento mais recente da Conab estima uma produção total maior que a da safra anterior, a chance de alta do café moído nos 12 meses seguintes diminui. Sinal esperado do coeficiente padronizado da logística para `conab_var_prod_total`: negativo.
- **H5 (bienalidade).** Em ano de bienalidade positiva do arábica (estimativa acima da safra anterior), a chance de alta nos 12 meses seguintes diminui. Sinal esperado para `conab_bienal_arabica`: negativo. Complemento descritivo: contar quantas vezes a variação anual da produção de arábica troca de sinal.
- **H8 (nova: clima do semiárido baiano e da Chapada Diamantina).** As anomalias de chuva em Dom Basílio e em Piatã têm efeito fraco sobre o preço nacional, porque a Bahia responde por cerca de 7% da produção do país (Conab, 2º levantamento de 2026: 4,7 de 66,7 milhões de sacas, das quais 1,2 milhão de arábica). Sinal esperado, como em H6: negativo para a chuva (menos chuva, preço maior depois). Expectativa registrada: sem ganho na validação cruzada. O uso principal desses dados é o alerta local para a família produtora.

### 3.2 Variáveis novas (nomes fixos)

| Variável | Hipótese | Definição |
|---|---|---|
| `conab_var_prod_total` | H1 | 100 × (`prod_total` / `prod_total_anterior` − 1), do levantamento mais recente com `data_divulgacao` até o último dia do mês _t_ |
| `conab_bienal_arabica` | H5 | +1 se `prod_arabica` > `prod_arabica_anterior` nesse mesmo levantamento; −1 se menor; 0 se igual |
| `chuva_anom_ba_l3` | H8 | Média simples da chuva (mm/dia, NASA POWER) dos pontos DOM_BASILIO e PIATA; anomalia em relação à média do mesmo mês em 2015 a 2022; defasagem de 3 meses. Mesma função que gera `chuva_anom_l3` |
| `chuva_anom_ba_l6` | H8 | Igual, com defasagem de 6 meses |

Colunas auxiliares, fora do modelo: `conab_safra_ref`, `conab_lev_ref`, `conab_data_divulgacao_ref`, `conab_meses_desde_divulgacao`.

### 3.3 Regra de decisão dos blocos

- Base de produção **R**: as 15 variáveis da variante com robusta.
- Blocos: **C** (as 2 variáveis da Conab) e **B** (as 2 variáveis de clima da Bahia). Variantes: R, R+C, R+B e R+C+B.
- Métrica de decisão: nota agrupada de CV (macro-F1) do RF de classificação, na configuração escolhida depois do desempate.
- Um bloco entra na produção só se a nota de R + bloco superar a de R em **mais de 0,03**, a mesma tolerância de desempate da constituição. Dentro de 0,03, fica a versão mais simples.
- Se os dois blocos passarem: R+C+B só fica se superar o melhor bloco isolado em mais de 0,03; senão, fica o bloco isolado de maior nota. Se a diferença entre R+C e R+B for de até 0,03, fica R+C, porque H1 e H5 têm base mais forte que H8.
- Se nenhum bloco passar, a produção fica em R.
- A logística, a regressão e o teste são relatados e não decidem.

### 3.4 Política de alertas (limiares fixados por raciocínio, não ajustados no teste)

Estado do mês, a partir da probabilidade de alta do RF de produção (P):

- **"Tendência de queda"** se P ≤ 0,40.
- **"Tendência de alta"** se P ≥ 0,65.
- **"Sem indicação"** se 0,40 < P < 0,65 (alerta A2, sinal fraco).

A barra mais alta para "alta" vem do custo assimétrico para a família produtora, descrito nas seções 5.3 e 6.2 do relatório: o erro mais caro é segurar a safra esperando uma alta que não vem.

O estado também vira "sem indicação" quando:

- **A1 (drift):** alguma variável de produção tem |z| > 3 em relação à média e ao desvio do treino;
- **A3 (divergência):** o RF e a logística de produção preveem classes diferentes.

Alertas informativos, que não mudam o estado:

- **A4 (dados defasados):** o levantamento da Conab usado tem mais de 6 meses, ou o último mês de clima da Bahia está mais de 2 meses antes do mês da previsão;
- **A5 (chuva baixa na região):** o z da chuva média dos últimos 3 meses (NASA POWER), em relação à mesma janela de calendário em 2015 a 2022, é ≤ −1 em DOM_BASILIO ou em PIATA. Se a média climatológica da janela for menor que 0,5 mm/dia (estação seca), o A5 não se aplica e o painel diz isso.

Textos fixos, sempre visíveis:

- "Previsão indicativa; não é recomendação de compra, venda ou estocagem."
- "Alta é confirmação, não ordem de segurar a safra."
- "O modelo errou justamente nas viradas (2023 e 2025)."
- "Antes de decidir, converse com a cooperativa e com a assistência técnica."

### 3.5 Todo resultado é relatado

Inclusive "nenhum bloco entrou", sinais contrários ao esperado e lacunas das fontes.

---

## 4. Emenda da constituição (v1.2.0 para v1.3.0, MINOR)

Nada é removido. Mostre o texto ao autor e peça aprovação antes de gravar. Acrescentar:

1. **Princípio III, modelo de produção:** "A partir da Fase D, o modelo de produção é a variante com robusta (`rf_classificacao` com as 15 variáveis de `FEATURES_MODELO_ROBUSTA`, mais os blocos aprovados pela regra pré-registrada), adotada na revisão que atendeu à avaliação do relatório final. A escolha é posterior ao teste e a validação cruzada quase não confirmou o ganho (RF 0,5982 para 0,6453; logística 0,7778 para 0,7498). O modelo de 13 variáveis da Fase B fica como referência histórica. A avaliação independente vem do monitoramento prospectivo, com meses que nenhum modelo viu."
2. **Princípio III, uso do teste:** "Na Fase D, toda leitura do teste é não independente e não decide nada."
3. **Pré-registro obrigatório** de hipóteses, variáveis, regra de decisão e limiares de alerta antes de qualquer resultado.
4. **Regra "as-of"** para fontes com data de divulgação (Conab): no mês _t_ só entra o que foi divulgado até o último dia de _t_.
5. **Additional Constraints, dados:** fontes novas (boletins da Conab, dados históricos das estações automáticas do INMET, 3 pontos novos do NASA POWER) entram só por acréscimo. O snapshot de 2026-11-28 continua sendo a referência das Fases B e C; ao fim da Fase D, um snapshot novo de `dados/brutos/`.
6. **Additional Constraints, dependências:** `pdfplumber` somente se aprovado pelo autor, registrado no `requirements-lock.txt`.
7. **Implantação:** a política de alertas da seção 3.4 é regra do painel e da previsão de produção.
8. **Atualização de dados (opcional):** só por acréscimo; meses já usados nunca mudam; revisões das fontes vão para uma tabela de revisões.

---

## 5. Especificação (para `/speckit.specify`)

**US1 (P1). Modelo de produção com robusta.**
- `config.FEATURES_PRODUCAO_BASE` = as 15 de `FEATURES_MODELO_ROBUSTA`. `config.FEATURES_MODELO` (13) não muda.
- `modelo_producao.joblib` (RF final e logística de comparação), na mesma pasta de `modelos_treinados_robusta.joblib`, e `modelo_producao.json` (lista de variáveis, hiperparâmetros, origem, data e SHA-256 dos dados de treino). O script 22 e o painel leem a lista de variáveis do JSON.
- Se a produção ficar em R, o `modelo_producao.joblib` guarda os mesmos modelos de `modelos_treinados_robusta.joblib`; conferir que as previsões nos 33 meses do teste são idênticas.
- O script 16 e as saídas dele não mudam.

**US2 (P1). Alertas conservadores.**
- `src/alertas.py` com uma função pura (por exemplo `avaliar_alertas(...)`) que aplica a seção 3.4 e devolve o estado do mês e a lista de alertas (código, texto, valor). Usada pelo script 22 e pelo painel.
- Leitura não independente, sem ajustar limiares: como a política classificaria os 33 meses do teste com o modelo de produção (quantos acertos, erros e "sem indicação", e em que meses).

**US3 (P1). Dados de safra da Conab.**
- `docs/mapa-fontes-conab.md`: publicações (boletim "Acompanhamento da safra brasileira de café"; série histórica; outras, se usadas), período, frequência, granularidade (Brasil e UF; arábica e conilon), acesso, formato e uso no projeto.
- `dados/brutos/conab/conab_levantamentos.csv` (seção 6.1) com as safras 2015 a 2026 e todos os levantamentos divulgados até a data da coleta, conferidos pelo autor.
- Variáveis as-of da seção 3.2, análise exploratória e teste de H1 e H5 pela regra 3.3.

**US4 (P1). Clima do semiárido baiano e da Chapada Diamantina.**
- NASA POWER em 3 pontos e estações automáticas do INMET A433 e A430 (A425 opcional), seção 6.2.
- Validação NASA POWER contra INMET; variáveis de H8; análise exploratória.

**US5 (P1). Avaliação dos blocos.**
- Script 21: reprodução de R antes de tudo, comparação das 4 variantes, decisão pela regra 3.3, gravação do modelo de produção final.

**US6 (P2). Painel.**
- Aba Previsão com o estado do mês, os alertas e os textos fixos.
- Aba nova "Contexto da família produtora" (só dados regionais públicos).
- Métricas com a comparação das variantes; Drift com as variáveis de produção; Limitações atualizada.

**US7 (P3, opcional). Atualização por acréscimo e previsão do último mês disponível.**

**US8 (P1). Testes, reprodução, documentação e pacote de retorno.**

**Critérios de sucesso:**

- **SC-D01:** os 53 testes da Fase C passam sem mudança; os 56 arquivos da reprodução da Fase C continuam com hash idêntico (comparar com `docs/hashes-faseC.txt`).
- **SC-D02:** os 3 arquivos da Fase B continuam idênticos: `validacao_cruzada.csv` (eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582), `hiperparametros_escolhidos.csv` (4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88) e `modelos_treinados.joblib` (36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44).
- **SC-D03:** R reproduz os números da seção 1.2 dentro de 1e-4.
- **SC-D04:** nenhum mês usa levantamento da Conab divulgado depois dele (teste automatizado).
- **SC-D05:** `conab_levantamentos.csv` com 100% das linhas conferidas e |arábica + conilon − total| ≤ 1,0 mil sacas em todas as linhas.
- **SC-D06:** completude por estação do INMET e por ano, e a validação NASA POWER contra INMET, relatadas.
- **SC-D07:** a decisão dos blocos sai da regra 3.3, sem usar o teste.
- **SC-D08:** todos os testes, antigos e novos, passam; o total é informado.
- **SC-D09:** a partir do novo snapshot de `dados/brutos/`, sem baixar nada (scripts 17 e 18 com a opção `--offline`, que só processa os arquivos já baixados), duas rodadas dos scripts 17 a 22 deixam as tabelas e figuras novas byte a byte iguais.
- **SC-D10:** pacote de retorno completo (seção 9).

---

## 6. Plano técnico (para `/speckit.plan`)

### 6.1 Conab: `src/17_conab_levantamentos.py`

**Fontes**

- Boletins recentes e datas de divulgação: https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe (safra 2026: 1º levantamento em 05/02/2026, 2º em 21/05/2026, 3º em 24/09/2026; o 4º, se já divulgado).
- Boletins antigos: links de download do portal antigo da Conab (antigo.conab.gov.br) e o repositório SBICafé da UFV, coleção "CONAB - Acompanhamento da Safra Brasileira": https://sbicafe.ufv.br/collections/dae6f3fb-93a1-4af7-97f5-43efdfba2ee6/browse/title
- Série histórica (planilhas `CafeTotalSerieHist.xls`, `CafeArbicaSerieHist.xls` e `CafeConilonSerieHist.xls`): o endereço antigo hoje redireciona para a página inicial da Conab no gov.br; procurar em Informações agropecuárias, Safras, Séries históricas. Usar só na análise exploratória e no plano B.
- A data impressa no boletim nem sempre é a da divulgação. Exemplos: o 1º levantamento da safra 2022 foi realizado em dezembro de 2021 e divulgado em janeiro de 2022; o 4º levantamento da safra 2024 saiu em janeiro de 2025. Use a data de divulgação pública (página da Conab ou notícia oficial da Conab ou da Agência Gov do mesmo dia). Se só o mês for conhecido, use o último dia do mês e marque `data_aproximada = sim`.

**Formato da tabela nos boletins**

A tabela "Comparativo de área em produção, produtividade e produção" (café total; arábica; conilon) tem, na linha BRASIL e em cada UF, 9 números: área em produção em ha (safra anterior, safra atual, variação %), produtividade em sc/ha (anterior, atual, variação %) e produção em mil sacas beneficiadas (anterior, atual, variação %). Separador de milhar "." e decimal ",".

**Fluxo**

1. O autor monta `dados/brutos/conab/boletins.csv` (safra, levantamento, url, data_divulgacao, data_aproximada, fonte_da_data).
2. O script baixa os PDFs para `dados/brutos/conab/pdf/` (mesma regra de versionamento do resto de `dados/brutos/`; os PDFs entram no snapshot) e grava o SHA-256 de cada um. Com `--offline`, não baixa nada e só processa os PDFs que já estão na pasta.
3. Extração: com `pdfplumber` (se aprovado), localizar as 3 tabelas e extrair as linhas BRASIL e BA. Quando a extração falhar, o autor transcreve. O script nunca preenche valor sozinho.
4. Conferência: o autor confere cada linha contra o PDF (coluna `conferido`).
5. Validações (impressas e gravadas em `relatorio/tabelas/conab_validacao.csv`): soma arábica + conilon contra o total (±1,0 mil sacas); datas de divulgação em ordem; `prod_total_anterior` de cada levantamento contra o valor do último levantamento da safra anterior (só relata as revisões, não falha); lista de levantamentos faltantes.

**Colunas de `dados/brutos/conab/conab_levantamentos.csv`** (produção em mil sacas beneficiadas)

| Coluna | Descrição |
|---|---|
| `safra` | Ano da safra (safra 2026 = colheita de 2026) |
| `levantamento` | 1 a 4 |
| `data_divulgacao` | AAAA-MM-DD |
| `data_aproximada` | sim/não |
| `prod_total`, `prod_total_anterior` | Brasil, café total: safra atual e safra anterior, como impressos no boletim |
| `prod_arabica`, `prod_arabica_anterior` | Brasil, arábica |
| `prod_conilon`, `prod_conilon_anterior` | Brasil, conilon |
| `prod_ba_total`, `prod_ba_total_anterior` | Bahia, café total (contexto; fora do modelo) |
| `prod_ba_arabica`, `prod_ba_arabica_anterior` | Bahia, arábica (contexto; fora do modelo) |
| `url`, `pagina`, `sha256_pdf` | Origem de cada linha |
| `conferido` | sim/não |

**Cobertura mínima:** do último levantamento divulgado antes de 2016-01 até o mais recente divulgado na data da coleta.

**Plano B (só com aprovação do autor):** se a tabela por levantamento não ficar pronta, usar a série histórica (valores finais por safra) com a regra "safra S disponível a partir de março de S+1", nas variáveis `conab_var_prod_total_final` e `conab_bienal_arabica_final`, marcadas como aproximação (valores finais podem ter revisões posteriores à divulgação).

### 6.2 Clima da Bahia: `src/18_clima_bahia.py`

**NASA POWER** (mesma função, mesmos parâmetros e mesmo tratamento do −999 do script de coleta que grava `clima_pontos.csv`; saída `dados/brutos/clima_pontos_bahia.csv`, de 2015-01 ao último mês disponível):

| Ponto | Latitude | Longitude | Papel |
|---|---|---|---|
| DOM_BASILIO | −13,7565 | −41,7677 | Sede municipal (IBGE 2910107), cerca de 440 m; entra na variável |
| PIATA | −13,155556 | −41,774167 | Coordenadas da estação INMET A430, Chapada Diamantina, cerca de 1.284 m; entra na variável |
| BRUMADO | −14,181944 | −41,672222 | Coordenadas da estação INMET A433; só validação |

Acrescentar a temperatura máxima (T2M_MAX) só para a análise exploratória e o painel. Conferir se dois pontos caem na mesma célula da grade do NASA POWER (séries idênticas) e registrar; DOM_BASILIO e BRUMADO estão a cerca de 48 km e podem cair na mesma célula.

**INMET, estações automáticas**

| Código | Estação | Situação no catálogo | Latitude | Longitude | Altitude | Instalação | Distância de Dom Basílio |
|---|---|---|---|---|---|---|---|
| A433 | BRUMADO | Operante | −14,181944 | −41,672222 | 473 m | 27/04/2008 | cerca de 48 km |
| A430 | PIATA | Pane | −13,155556 | −41,774167 | 1.284 m | 02/05/2008 | cerca de 67 km |
| A425 | LENCOIS (opcional) | Pane | −12,557778 | −41,388889 | 438 m | 04/04/2008 | cerca de 140 km |

- Fonte: https://portal.inmet.gov.br/dadoshistoricos, um ZIP por ano com todas as estações automáticas (o de 2026 vai até 30/06/2026). Baixar 2015 a 2026 para uma pasta de cache fora do repositório (configurada em `config.py`), registrar o SHA-256 de cada ZIP e copiar para `dados/brutos/inmet/` só os CSV das estações acima. Com `--offline`, o script lê só `dados/brutos/inmet/`.
- Leitura: linhas de metadados no topo, separador ";", decimal ",", codificação latin-1 e −9999 para ausente. Os formatos variam entre anos (datas, ponto e vírgula no fim da linha, colunas vazias); o leitor precisa tratar essas variações e ter teste com amostras de anos diferentes.
- Agregação: horário para diário (horário local, UTC−3; os dados vêm em UTC) e diário para mensal: chuva total do mês e média em mm/dia; média das máximas e das mínimas diárias. Mês válido só com pelo menos 80% das horas com registro de chuva; senão, ausente.
- Saídas: `dados/brutos/inmet_mensal.csv` e `relatorio/tabelas/inmet_completude.csv` (% de meses válidos por estação e ano).
- Meses depois de 30/06/2026: o download manual de CSV em tempo.inmet.gov.br (janela máxima de 6 meses) serve só para o painel, nunca para o modelo.

### 6.3 Dataset: `src/19_dataset_faseD.py`

Gera `dados/processados/dataset_mensal_faseD.csv` = `dataset_mensal.csv` (todas as colunas e linhas idênticas) mais as colunas novas da seção 3.2 e as auxiliares. Mesmas linhas (2016-01 a 2026-09). Imprimir os ausentes das colunas novas e em que linhas estão.

### 6.4 Análise exploratória: `src/20_eda_faseD.py`

Figuras (com a nota de resultado indicativo quando houver teste):

- `20_conab_producao_bienalidade.png`: produção por safra (arábica e conilon), Brasil, com a Bahia destacada e o sinal da bienalidade do arábica.
- `21_conab_vs_alvo.png`: `conab_var_prod_total` (em degraus, as-of) e `alvo_acum_12m` no tempo, com as datas de divulgação marcadas.
- `22_validacao_power_inmet.png`: chuva mensal NASA POWER contra INMET em Brumado e Piatã.
- `23_chuva_bahia_anomalias.png`: anomalias de chuva em Dom Basílio e Piatã, de 2015 ao último mês.

Tabelas:

- `conab_producao_por_safra.csv`: safras 2015 a 2026; Brasil, arábica, conilon, Bahia e Bahia arábica; variação %; sinal da bienalidade; levantamento e data usados.
- `conab_alternancia_arabica.csv`: sinal da variação anual do arábica e contagem de trocas de sinal.
- `correlacao_blocos_alvo_treino.csv`: correlação de Pearson das 4 variáveis novas com `alvo_alta` e `alvo_acum_12m` no treino, como na tabela de correlações da Fase B.
- `validacao_power_inmet.csv`: por estação, meses válidos em comum, correlação da chuva mensal, correlação das anomalias e viés médio (mm/dia).

### 6.5 Avaliação dos blocos: `src/21_avaliar_blocos.py`

1. Conferir os hashes da Fase B (SC-D02) e reproduzir R (CV e teste) dentro de 1e-4. Se não bater, parar e perguntar.
2. Para R, R+C, R+B e R+C+B: mesmas grades, CV e desempate; imprimir a nota de cada configuração, como na saída do script 15.
3. Aplicar a regra 3.3; imprimir e gravar `relatorio/tabelas/decisao_blocos_faseD.txt`.
4. Métricas de teste das 4 variantes (acurácia, precisão, recall e F1 por classe, macro-F1, acurácia balanceada, AUC-ROC, matriz de confusão) marcadas "leitura não independente"; regressão (Ridge e RF) com RMSE e MAE na CV e no teste.
5. Coeficientes padronizados da logística e importâncias do RF de todas as variantes; conferir o sinal das variáveis novas contra a seção 3.1.
6. Erros por ano e tipo do modelo de produção contra o de 13 variáveis, como no item (2) do script 15.
7. Gravar `comparacao_blocos_faseD.csv`, `coeficientes_importancias_faseD.csv`, `erros_producao_faseD.csv`, `modelo_producao.joblib`, `modelo_producao.json` e a figura `24_comparacao_blocos_cv.png`.
8. Restaurar o `config` ao fim, como fez o script 15.

### 6.6 Previsão de produção: `src/22_prever_producao.py [AAAA-MM]`

- Mês padrão: o último com todas as variáveis de produção (no snapshot, 2026-09).
- Saídas: classe e probabilidade de alta do RF (final) e da logística (comparação); o modelo de 13 variáveis como referência; drift das variáveis de produção; estado e alertas da política (seção 3.4). Tabelas `previsao_producao_AAAA-MM.csv`, `alertas_AAAA-MM.csv` e `monitoramento_drift_producao_AAAA-MM.csv`.
- Mesmos avisos do script 16.
- Para 2026-09, imprimir lado a lado a previsão da Fase C (RF de 13 variáveis, 0,1638) e a de produção.

### 6.7 Painel (`app/painel.py`)

- **Previsão:** estado do mês em destaque ("tendência de queda", "tendência de alta" ou "sem indicação"), probabilidades marcadas como indicativas, alertas A1 a A5 e os textos fixos da seção 3.4; o modelo de 13 variáveis aparece só como referência.
- **Métricas e variáveis:** métricas do modelo de produção (com o aviso de leitura não independente), importâncias e a comparação das 4 variantes.
- **Drift:** variáveis de produção.
- **Contexto da família produtora (aba nova):** último levantamento da Conab (Brasil, arábica, conilon, Bahia e Bahia arábica, com a data de divulgação e a bienalidade); chuva dos últimos 12 meses em Dom Basílio e Piatã contra o normal de 2015 a 2022 (NASA POWER, com o INMET quando houver); alerta A5. Texto informativo, sem nenhum dado da propriedade.
- **Limitações:** atualizar o item do modelo escolhido depois do teste (agora a variante com robusta, adotada na revisão); trocar o item "só arábica no modelo principal"; acrescentar que a Bahia responde por cerca de 7% da produção nacional e que a estação de Piatã aparece em pane no catálogo do INMET.
- Verificação automática como na Fase C (`streamlit.testing.v1.AppTest` sem exceção e `/_stcore/health` devolvendo `ok`). Capturas pelo autor: `25_painel_previsao_producao.png` e `26_painel_contexto_familia.png`.

### 6.8 Atualização por acréscimo (opcional): `src/23_atualizar_dados.py`

- Recoletar as fontes para `dados/brutos/atualizacao_AAAA-MM-DD/`, sem tocar no snapshot. A planilha Pink Sheet do Banco Mundial continua baixada à mão. Se for preciso mudar os scripts 01 a 05, só com parâmetro opcional cujo padrão mantém o comportamento atual, provado pela reprodução dos 56 arquivos.
- Comparar os meses em comum com o snapshot e gravar `revisoes_fontes.csv` (maior diferença absoluta por fonte e coluna). Os meses já usados ficam como estão.
- Montar `dataset_mensal_faseD_atualizado.csv` = linhas congeladas + meses novos; rodar o script 22 no último mês completo.
- Monitoramento prospectivo: se o alvo já for conhecido para meses depois de 2025-09 (por exemplo 2025-10, que depende do IPCA até 2026-10), registrar os acertos do modelo de produção nesses meses, com o aviso de amostra muito pequena.

### 6.9 Testes novos

- `tests/test_conab_asof.py`: nenhum mês usa levantamento divulgado depois dele; alterar um levantamento futuro não muda os meses anteriores; validações de soma e de datas.
- `tests/test_clima_bahia.py`: as variáveis novas só usam dados até o mês (no padrão de `test_variavel_so_usa_dados_ate_o_mes`); −999 e −9999 viram ausentes; o leitor do INMET lê amostras com os formatos de anos diferentes.
- `tests/test_producao.py`: a lista de variáveis do JSON bate com a decisão; se a produção for R, o macro-F1 de teste é 0,6330 e a AUC-ROC 0,7391 (±1e-4); os arquivos da Fase B não mudaram.
- `tests/test_alertas.py`: cada regra; as bordas 0,40 e 0,65; a precedência (A1 e A3 forçam "sem indicação"); A4 e A5 não mudam o estado; o A5 não se aplica na estação seca.
- Os testes não tocam em arquivo real de `dados/` (usar `tmp_path` e `monkeypatch`, como na Fase C).

### 6.10 Reprodução e snapshot

- Ao fim: SC-D01, SC-D02 e SC-D09.
- Snapshot novo de `dados/brutos/` (com Conab, INMET e NASA POWER da Bahia), guardado pelo autor fora do repositório, como em 2026-11-28.
- README: seção "Fase D" com a ordem dos scripts 17 a 22 (e 23), a política de alertas e o modelo de produção.

---

## 7. Ordem de execução e commits sugeridos

1. `docs: amend constitution to v1.3.0 for phase D`
2. `docs: preregister phase D hypotheses, features, decision rule and alert policy`
3. `docs: add phase D spec, plan and tasks`
4. `feat: adopt robusta variant as production model`
5. `feat: add conservative alert policy`
6. `feat: add conab crop surveys with as-of rule`
7. `feat: add bahia semiarid and chapada diamantina climate data`
8. `feat: build phase D dataset`
9. `feat: add phase D exploratory analysis`
10. `feat: evaluate conab and bahia climate blocks`
11. `feat: add production forecast with alerts`
12. `feat: add family context tab to dashboard`
13. `test: add tests for conab, bahia climate, production and alerts`
14. `feat: add append-only data update` (opcional)
15. `docs: update README and add phase D return package`

Os itens 4 e 5 não dependem de dados novos e podem ser entregues primeiro.

---

## 8. Checklist de conclusão

- [ ] Verificação de partida feita e `docs/hashes-faseC.txt` gravado.
- [ ] Emenda v1.3.0 aprovada pelo autor e gravada.
- [ ] Pré-registro commitado antes de qualquer resultado com o alvo.
- [ ] `docs/mapa-fontes-conab.md` e `conab_levantamentos.csv` conferidos (SC-D05).
- [ ] Clima da Bahia coletado; completude e validação relatadas (SC-D06).
- [ ] R reproduzido (SC-D03); blocos avaliados e decisão pela regra 3.3 (SC-D07).
- [ ] Modelo de produção gravado (joblib e JSON); script 22 rodado para 2026-09.
- [ ] Painel atualizado e verificado; capturas 25 e 26 feitas pelo autor.
- [ ] Todos os testes passando (SC-D08); reprodução conferida (SC-D01, SC-D02, SC-D09).
- [ ] `docs/registro-de-correcoes.md` atualizado; README atualizado.
- [ ] `docs/pacote-de-retorno-faseD.md` completo.

---

## 9. Pacote de retorno da Fase D (`docs/pacote-de-retorno-faseD.md`)

Topo do arquivo, com três ressalvas: (1) toda métrica de teste da Fase D é leitura não independente; (2) o teste tem 33 linhas, cerca de 3 janelas independentes; (3) as previsões são indicativas.

1. **Resumo:** um item por ponto da avaliação, com o que foi feito e os números principais.
2. **Verificações de reprodução:** SC-D01, SC-D02, SC-D03 e SC-D09, com os hashes antes e depois.
3. **Pré-registro:** cópia de `docs/preregistro-faseD.md`, com o hash e a data do commit.
4. **Mapa das fontes da Conab:** cópia de `docs/mapa-fontes-conab.md`.
5. **Conab:** `conab_levantamentos.csv` inteiro; `conab_validacao.csv`; revisões entre levantamentos; datas aproximadas; plano B usado ou não.
6. **Saídas completas dos scripts 17 e 18.**
7. **Clima da Bahia:** pontos, se algum caiu na mesma célula do NASA POWER, completude do INMET por estação e ano, validação NASA POWER contra INMET.
8. **Saída completa do script 19:** linhas, colunas novas e ausentes.
9. **Saída completa do script 20** e as tabelas da seção 6.4.
10. **Saída completa do script 21:** notas por configuração, comparação das 4 variantes, decisão, coeficientes, importâncias, sinais contra o esperado e erros por ano e tipo.
11. **Saída completa do script 22** (2026-09; e o último mês, se a atualização opcional for feita).
12. **Política de alertas nos 33 meses do teste** (leitura não independente): estado de cada mês, com acertos, erros e "sem indicação".
13. **Painel:** abas, textos dos alertas e dos avisos, verificação automática e lista das capturas.
14. **Testes:** comando, total e lista dos testes novos.
15. **Tabelas novas:** conteúdo com 4 casas decimais.
16. **Figuras novas:** lista (20 a 26).
17. **Respostas para as seções do relatório:** 1.5 (H1, H5 e H8 com o resultado), 2.1, 2.2 (dicionário das colunas novas), 2.3 (lacunas do INMET, revisões da Conab, datas aproximadas), 2.4, 3.2, 3.3, 4.2, 4.3, 5.1, 5.2, 5.3, 6.1, 6.2 (apoio à família), 6.4, 6.5 e Apêndice A (scripts, testes e dependências da Fase D).
18. **Decisões, desvios e limitações** (do `docs/registro-de-correcoes.md`).
19. **Commits da Fase D.**
20. **Versões das bibliotecas.**
21. **Dúvidas pendentes** para o chat de metodologia e relatório.

---

## 10. Pare e pergunte ao autor quando

- Precisar instalar qualquer dependência (por exemplo, o `pdfplumber`).
- Um valor da Conab estiver ilegível, divergir entre tabelas ou entre o PDF e a notícia, ou faltar a data de divulgação.
- Quiser usar o plano B da Conab.
- Uma estação do INMET tiver menos de 50% de meses válidos em 2015 a 2022.
- A reprodução de R ou da Fase B divergir mais que 1e-4.
- Qualquer arquivo da reprodução da Fase C mudar de hash.
- Alguma regra deste prompt conflitar com a constituição ou com o código.
