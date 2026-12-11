# Feature Specification: Fase D — revisão após a avaliação do relatório final (Conab, clima do semiárido baiano, modelo de produção e alertas conservadores)

**Feature Branch**: `003-fase-d-conab-clima-producao`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "Fase D: revisão após a avaliação do relatório final, conforme as seções 1, 2, 3 e 5 de docs/prompt_copilot_faseD.md. Pasta specs/003-fase-d-conab-clima-producao."

## Contexto

O projeto prevê a variação acumulada do IPCA do café moído nos 12 meses seguintes, em nível nacional, e serve de apoio informativo à família produtora (Café do Autista, Bahia). As Fases A a C estão concluídas (fim da Fase C em 2026-11-28): 53 testes passando, reprodução dos scripts 05 a 16 com 56 arquivos de `dados/` e `relatorio/` de hash idêntico (registrados em `docs/hashes-faseC.txt`) e painel só leitura. A Fase D está sob a constituição v1.3.0 e o pré-registro `docs/preregistro-faseD.md` (commits `2fcd674`, `f32e310` e `884d5e1`), feito antes de qualquer cálculo com o alvo.

A avaliação do relatório final apontou quatro pontos de melhoria:

1. Mapear e incorporar dados oficiais de safra da Conab (hipóteses H1 e H5, até aqui não testadas).
2. Expandir o clima para estações do semiárido baiano e da Chapada Diamantina (hipótese nova H8).
3. Adotar a variante com café robusta (Fase C, 15 variáveis) como pipeline principal de produção.
4. Manter alertas conservadores no painel de apoio à família.

Estado de partida: modelo final da Fase C é o `rf_classificacao` de 13 variáveis, escolhido depois do teste; a variante com robusta tem números a reproduzir (nota agrupada de CV: RF de classificação 0,6453, logística 0,7498, Ridge 31,2784, RF de regressão 34,6379; teste, leitura não independente: RF macro-F1 0,6330, acurácia balanceada 0,6478, acurácia 0,6667, F1 da alta 0,7442, AUC-ROC 0,7391; RMSE do RF de regressão 27,3014 e do Ridge 32,2740). O clima atual é a média de 4 pontos do NASA POWER (Varginha, Patrocínio, Franca, Linhares); o semiárido baiano não está representado.

A Fase D só acrescenta: nada existente (dataset, scripts 01 a 16, saídas deles) é sobrescrito. O protocolo da Fase B vale integralmente (treino 2016-01 a 2021-12, 72 linhas; 2022 fora; teste 2023-01 a 2025-09, 33 linhas; mesma validação cruzada temporal, grades, pesos, semente 42 e desempate). O teste já foi lido nas Fases B e C: na Fase D toda métrica de teste é "leitura não independente" e nenhuma decisão usa o teste.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Modelo de produção com robusta (Priority: P1)

O autor quer que a variante com robusta (15 variáveis) passe a ser o modelo de produção, com o modelo de 13 variáveis mantido só como referência histórica, e que o modelo de produção seja um artefato versionado, com sua lista de variáveis e origem registradas, que o painel e a previsão leem sem lista fixa no código.

**Why this priority**: responde ao ponto 3 da avaliação e é a base para alertas, avaliação de blocos e painel. Não depende de nenhum dado novo.

**Independent Test**: carregar o modelo de produção gravado e comparar as previsões nos 33 meses do teste com as de `modelos_treinados_robusta.joblib`; conferir que a lista de variáveis lida do arquivo de descrição bate com a decisão registrada.

**Acceptance Scenarios**:

1. **Given** a variante com robusta reproduzida, **When** o modelo de produção é gravado, **Then** existem o arquivo do modelo (RF final e logística de comparação) e o arquivo de descrição (lista de variáveis, hiperparâmetros, origem, data e SHA-256 dos dados de treino) na mesma pasta de `modelos_treinados_robusta.joblib`.
2. **Given** que nenhum bloco novo seja aprovado e a produção fique na base de 15 variáveis, **When** o modelo de produção é carregado, **Then** as previsões nos 33 meses do teste são idênticas às do modelo da variante com robusta.
3. **Given** o modelo de produção gravado, **When** a previsão de lote e o painel precisam da lista de variáveis, **Then** eles a leem do arquivo de descrição, não de uma lista fixa no código.
4. **Given** as constantes existentes, **When** a Fase D acrescenta a lista de 15 variáveis da base de produção, **Then** a lista de 13 variáveis da Fase B e a previsão em lote da Fase C (script 16 e saídas) permanecem inalteradas.

---

### User Story 2 - Alertas conservadores (Priority: P1)

A família produtora quer que o sistema diga "sem indicação" quando o sinal é fraco ou não confiável, em vez de forçar uma direção, e que alertas informativos mostrem dados defasados e chuva baixa na região.

**Why this priority**: responde ao ponto 4 da avaliação; o erro mais caro para a família é segurar a safra esperando uma alta que não vem.

**Independent Test**: aplicar a política a probabilidades e condições de entrada sintéticas de teste unitário (só o código da regra, sem dados reais) e conferir cada limiar, borda e precedência; depois classificar os 33 meses do teste com o modelo de produção, como leitura não independente.

**Acceptance Scenarios**:

1. **Given** probabilidade de alta P ≤ 0,40, **When** não há drift nem divergência, **Then** o estado é "tendência de queda"; com P ≥ 0,65, "tendência de alta"; com 0,40 < P < 0,65, "sem indicação" (alerta A2, sinal fraco).
2. **Given** alguma variável de produção com |z| > 3 em relação à média e ao desvio do treino (A1), ou RF e logística de produção com classes diferentes (A3), **When** o estado é calculado, **Then** o estado é "sem indicação", independentemente de P.
3. **Given** levantamento da Conab com mais de 6 meses, ou último mês de clima da Bahia a mais de 2 meses do mês da previsão (A4), ou z da chuva média dos últimos 3 meses ≤ −1 em Dom Basílio ou Piatã em relação à mesma janela de 2015 a 2022 (A5), **When** o estado é calculado, **Then** o alerta aparece como informativo e o estado não muda.
4. **Given** média climatológica da janela de 3 meses menor que 0,5 mm/dia (estação seca), **When** o A5 seria avaliado, **Then** o A5 não se aplica e a mensagem diz isso.
5. **Given** os 33 meses do teste e o modelo de produção, **When** a política é aplicada sem ajustar limiares, **Then** o relatório mostra, como leitura não independente, quantos meses tiveram acerto, erro e "sem indicação", e em quais meses.

---

### User Story 3 - Dados de safra da Conab (Priority: P1)

O autor quer incorporar a produção de café da Conab por levantamento (e não só o valor final da safra), com a data de divulgação de cada levantamento, para testar as hipóteses H1 (safra maior reduz a chance de alta) e H5 (bienalidade positiva do arábica reduz a chance de alta) sem vazamento temporal.

**Why this priority**: responde ao ponto 1 da avaliação, destrava H1 e H5, e a regra "as-of" é o principal risco metodológico da fase.

**Independent Test**: com a tabela de levantamentos conferida, montar as variáveis de cada mês e verificar que nenhuma usa levantamento divulgado depois do último dia do mês; alterar um levantamento futuro e conferir que os meses anteriores não mudam.

**Acceptance Scenarios**:

1. **Given** as publicações da Conab, **When** o mapeamento é concluído, **Then** `docs/mapa-fontes-conab.md` descreve cada fonte (boletim "Acompanhamento da safra brasileira de café", série histórica e outras usadas): período, frequência, granularidade (Brasil e UF; arábica e conilon), acesso, formato e uso no projeto.
2. **Given** a tabela de levantamentos das safras 2015 a 2026, cobrindo do último levantamento divulgado antes de 2016-01 até o mais recente divulgado na data da coleta, **When** o autor a confere contra os PDFs, **Then** 100% das linhas ficam marcadas como conferidas e |arábica + conilon − total| ≤ 1,0 mil sacas em todas as linhas.
3. **Given** uma data de divulgação conhecida só pelo mês, **When** ela é registrada, **Then** vale o último dia do mês e a linha é marcada como data aproximada; a data impressa no boletim nunca substitui a data de divulgação pública.
4. **Given** o mês _t_, **When** as variáveis `conab_var_prod_total` e `conab_bienal_arabica` são calculadas, **Then** vêm do levantamento mais recente com data de divulgação até o último dia de _t_, com as colunas auxiliares (safra, levantamento, data de divulgação e meses desde a divulgação).
5. **Given** a tabela de levantamentos, **When** as validações rodam, **Then** são impressas e gravadas: soma arábica + conilon contra o total, ordem das datas, comparação do valor "anterior" de cada levantamento com o último levantamento da safra anterior (só relata revisões, não falha) e a lista de levantamentos faltantes.
6. **Given** a análise exploratória, **When** H1 e H5 são avaliadas, **Then** o sinal dos coeficientes padronizados da logística é comparado com o esperado (negativo nos dois casos), e o número de trocas de sinal da variação anual do arábica é contado.

---

### User Story 4 - Clima do semiárido baiano e da Chapada Diamantina (Priority: P1)

O autor quer coletar clima de Dom Basílio e da Chapada Diamantina (Piatã), com dados do NASA POWER e de estações automáticas do INMET, validar um contra o outro e testar a hipótese H8 (efeito fraco das anomalias de chuva baiana sobre o preço nacional). O uso principal é o alerta local para a família.

**Why this priority**: responde ao ponto 2 da avaliação e alimenta o alerta A5 e a aba de contexto da família.

**Independent Test**: processar os dados já baixados (modo sem rede), conferir completude por estação e ano e a validação NASA POWER contra INMET; verificar que as variáveis de H8 só usam dados até o mês.

**Acceptance Scenarios**:

1. **Given** os 3 pontos novos (DOM_BASILIO e PIATA, que entram na variável; BRUMADO, só validação), **When** a coleta do NASA POWER roda, **Then** a série mensal de 2015 até o último mês disponível é gravada com os mesmos parâmetros e o mesmo tratamento do valor ausente (−999) da coleta existente, mais a temperatura máxima só para exploração e painel.
2. **Given** os pontos coletados, **When** é conferida a grade do NASA POWER, **Then** o relatório registra se dois pontos caem na mesma célula (séries idênticas).
3. **Given** os arquivos históricos do INMET de 2015 a 2026 para as estações A433 (Brumado) e A430 (Piatã), com A425 (Lençóis) opcional, **When** são lidos e agregados, **Then** o formato de cada ano é tratado, ausentes (−9999) viram ausência, e o mês só é válido com pelo menos 80% das horas com registro de chuva.
4. **Given** as estações, **When** a completude é calculada, **Then** o relatório traz % de meses válidos por estação e ano; estação com menos de 50% de meses válidos em 2015 a 2022 interrompe o trabalho para decisão do autor.
5. **Given** NASA POWER e INMET, **When** a validação roda, **Then** o relatório traz, por estação, meses válidos em comum, correlação da chuva mensal, correlação das anomalias e viés médio (mm/dia).
6. **Given** os pontos DOM_BASILIO e PIATA, **When** as variáveis `chuva_anom_ba_l3` e `chuva_anom_ba_l6` são calculadas, **Then** usam a mesma função e a mesma climatologia (2015 a 2022) que as de `chuva_anom_l3` e `chuva_anom_l6`, sem usar dados posteriores ao mês.

---

### User Story 5 - Avaliação dos blocos novos com regra pré-registrada (Priority: P1)

O autor quer saber se os blocos de Conab (C) e de clima da Bahia (B) melhoram o modelo de produção, comparando R (15 variáveis), R+C, R+B e R+C+B, com a decisão feita pela regra do pré-registro e sem usar o teste.

**Why this priority**: é o que decide a composição final do modelo de produção, e a regra precisa ser aplicada exatamente como pré-registrada.

**Independent Test**: reproduzir R dentro de 1e-4 dos números de partida; imprimir a nota de CV de cada configuração das 4 variantes e a decisão resultante, conferindo-a à mão pela regra.

**Acceptance Scenarios**:

1. **Given** os arquivos da Fase B, **When** a avaliação começa, **Then** os 3 hashes da Fase B são conferidos e R é reproduzido (CV e teste) dentro de 1e-4; se divergir, o trabalho para e pergunta ao autor.
2. **Given** as 4 variantes, **When** a validação cruzada temporal roda com as mesmas grades, pesos, semente e desempate, **Then** a nota agrupada (macro-F1) do RF de classificação é impressa para cada configuração e variante.
3. **Given** as notas, **When** a regra de decisão é aplicada, **Then** um bloco entra só se R + bloco superar R em mais de 0,03; R+C+B só fica se superar o melhor bloco isolado em mais de 0,03; se a diferença entre R+C e R+B for de até 0,03, fica R+C; se nenhum bloco passar, a produção fica em R. A decisão é impressa e gravada.
4. **Given** as 4 variantes, **When** as métricas são reportadas, **Then** logística, regressão (Ridge e RF) e teste são relatados, marcados "leitura não independente", e não decidem.
5. **Given** as variáveis novas, **When** os coeficientes da logística são lidos, **Then** os sinais são comparados com os esperados em H1, H5 e H8 e o resultado é relatado, mesmo contrário ao esperado ou "nenhum bloco entrou".
6. **Given** a decisão, **When** a avaliação termina, **Then** o modelo de produção final (US1) é gravado com a lista de variáveis decidida e o `config` é restaurado ao estado original.

---

### User Story 6 - Painel com estado do mês e contexto da família (Priority: P2)

A família produtora e o autor querem ver no painel o estado do mês (tendência de queda, tendência de alta ou sem indicação), os alertas e os textos fixos de cautela, além de uma aba de contexto regional com dados públicos.

**Why this priority**: entrega o ponto 4 da avaliação para quem usa o painel, mas depende das histórias 1, 2, 3, 4 e 5.

**Independent Test**: abrir o painel por teste automático sem exceção e conferir os textos obrigatórios; conferir que a aba de contexto não mostra dado da propriedade.

**Acceptance Scenarios**:

1. **Given** o modelo de produção e a previsão do mês, **When** a aba Previsão é aberta, **Then** mostra o estado do mês em destaque, probabilidades marcadas como indicativas, alertas A1 a A5 e os 4 textos fixos ("Previsão indicativa; não é recomendação de compra, venda ou estocagem."; "Alta é confirmação, não ordem de segurar a safra."; "O modelo errou justamente nas viradas (2023 e 2025)."; "Antes de decidir, converse com a cooperativa e com a assistência técnica."); o modelo de 13 variáveis aparece só como referência.
2. **Given** a aba Métricas e variáveis, **When** é aberta, **Then** traz as métricas do modelo de produção com aviso de leitura não independente, as importâncias e a comparação das 4 variantes.
3. **Given** a aba Drift, **When** é aberta, **Then** cobre as variáveis de produção.
4. **Given** a aba nova "Contexto da família produtora", **When** é aberta, **Then** mostra o último levantamento da Conab (Brasil, arábica, conilon, Bahia e Bahia arábica, com data de divulgação e bienalidade), a chuva dos últimos 12 meses em Dom Basílio e Piatã contra o normal de 2015 a 2022 e o alerta A5, só com dados regionais públicos.
5. **Given** a aba Limitações, **When** é aberta, **Then** descreve o modelo escolhido depois do teste (agora a variante com robusta, adotada na revisão), a Bahia com cerca de 7% da produção nacional e a estação de Piatã em pane no catálogo do INMET.
6. **Given** qualquer tela ou mensagem, **When** inspecionada, **Then** nenhuma recomenda comprar, vender, segurar ou estocar, e nenhuma mostra dados da propriedade da família.

---

### User Story 7 - Atualização por acréscimo e previsão do último mês (Priority: P3, opcional)

O autor quer, se houver tempo, recoletar as fontes sem tocar no snapshot, registrar as revisões das fontes e prever o último mês completo, além de registrar acertos em meses depois de 2025-09 cujo alvo já seja conhecido.

**Why this priority**: opcional; a avaliação independente do modelo vem do monitoramento prospectivo, mas a fase se completa sem ela.

**Independent Test**: rodar a atualização e conferir que os meses já usados continuam iguais e que a tabela de revisões lista as diferenças por fonte e coluna.

**Acceptance Scenarios**:

1. **Given** fontes recoletadas em pasta própria de atualização, **When** os meses em comum com o snapshot são comparados, **Then** a maior diferença absoluta por fonte e coluna é gravada e os meses já usados ficam como estão.
2. **Given** meses novos, **When** o conjunto atualizado é montado, **Then** é linhas congeladas mais meses novos e a previsão é feita no último mês completo.
3. **Given** meses depois de 2025-09 com alvo conhecido, **When** o modelo de produção é avaliado neles, **Then** os acertos são registrados com o aviso de amostra muito pequena.

---

### User Story 8 - Testes, reprodução, documentação e pacote de retorno (Priority: P1)

O autor quer que a Fase D seja verificável: testes novos que cobrem as regras críticas, comprovação de que o que já existia não mudou, reprodução repetível das saídas novas e um pacote de retorno completo para o relatório.

**Why this priority**: sem isso nenhum resultado da fase é confiável.

**Independent Test**: rodar todos os testes, conferir os hashes dos 56 arquivos e dos 3 arquivos da Fase B, rodar duas vezes as etapas novas a partir do novo snapshot e comparar as saídas.

**Acceptance Scenarios**:

1. **Given** o código novo, **When** todos os testes rodam, **Then** os 53 da Fase C passam sem mudança e os novos cobrem: regra "as-of" da Conab, validações de soma e de datas; leitura dos formatos do INMET de anos diferentes e tratamento de −999 e −9999; ausência de vazamento nas variáveis da Bahia; consistência do modelo de produção; e cada regra de alerta, bordas, precedência e A5 na estação seca. Os testes não tocam em arquivos reais de `dados/`.
2. **Given** a Fase D concluída, **When** os hashes são comparados com `docs/hashes-faseC.txt`, **Then** os 56 arquivos da Fase C e os 3 da Fase B são idênticos.
3. **Given** o novo snapshot de `dados/brutos/` e as etapas de coleta da Conab e do INMET em modo sem download, **When** o conjunto das etapas novas roda duas vezes, **Then** as tabelas e figuras novas ficam byte a byte iguais.
4. **Given** a Fase D concluída, **When** o autor abre o pacote de retorno, **Then** ele segue a estrutura de 21 itens da seção 9 do prompt, com as 3 ressalvas no topo (leituras de teste não independentes; teste de 33 linhas com cerca de 3 janelas independentes; previsões indicativas), números só de saídas reais, o hash e a data do commit do pré-registro, e o registro de correções e o README atualizados.

---

### Edge Cases

- Um valor da Conab ilegível, divergente entre tabelas ou entre o PDF e a notícia, ou sem data de divulgação: o trabalho para e o autor decide; nenhum valor é preenchido sozinho.
- Mês anterior ao primeiro levantamento divulgado: o levantamento mais recente antes de 2016-01 cobre o início; se ainda faltar, os valores ficam ausentes e são relatados.
- Revisão de um levantamento depois da divulgação (valor "anterior" que muda): só é relatada, nunca reescreve o histórico.
- Dois levantamentos divulgados no mesmo mês: vale o mais recente com data até o último dia do mês.
- Estação do INMET em pane ou com falhas longas (Piatã): meses sem 80% das horas ficam ausentes e a completude é relatada; abaixo de 50% de meses válidos em 2015 a 2022, para e pergunta.
- Formatos do INMET que mudam entre anos (datas, separador no fim da linha, colunas vazias).
- Dois pontos do NASA POWER na mesma célula da grade: registrado, e a variável de H8 é interpretada com essa ressalva.
- Janela de 3 meses em estação seca (média climatológica < 0,5 mm/dia): A5 não se aplica.
- Probabilidade exatamente em 0,40 ou 0,65: pertence a "tendência de queda" e "tendência de alta", respectivamente.
- Dados da Bahia sem mês recente (INMET só até 2026-06 no download anual): o A4 sinaliza defasagem e o INMET depois dessa data não entra no modelo.
- Qualquer arquivo da reprodução da Fase C, ou da Fase B, que mude de hash: o trabalho para e o autor decide.
- Dependência nova (por exemplo, para ler PDFs) ou plano B para a Conab (série histórica com disponibilidade aproximada): só com aprovação explícita do autor.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O sistema MUST usar apenas dados reais; valor inexistente MUST ficar ausente e ser relatado, nunca estimado, completado ou inventado.
- **FR-002**: Antes de qualquer mudança, o sistema MUST registrar a verificação de partida (53 testes passando e SHA-256 dos 56 arquivos da Fase C em `docs/hashes-faseC.txt`) e, no fim, MUST conferir que os 56 continuam idênticos.
- **FR-003**: A Fase D MUST ser só acréscimo: dataset, scripts 01 a 16 e saídas existentes MUST NOT mudar; a configuração central só recebe acréscimos; os arquivos novos usam scripts a partir do 17 e tabelas e figuras novas.
- **FR-004**: O protocolo da Fase B MUST ser mantido (divisão temporal com intervalo de 12 meses, validação cruzada temporal, grades, padronização dentro do pipeline, pesos balanceados, semente 42, desempate pela configuração mais simples dentro de 0,03 em macro-F1 ou 3% em RMSE).
- **FR-005**: Nenhuma decisão MUST usar o teste; toda métrica de teste nova MUST ser marcada "leitura não independente".
- **FR-006**: O pré-registro MUST preceder qualquer resultado com o alvo (`docs/preregistro-faseD.md`) e MUST NOT ser alterado; resultados contrários ao esperado, lacunas e "nenhum bloco entrou" MUST ser relatados.
- **FR-007**: Nenhuma variável do mês _t_ MUST usar informação publicada depois do último dia de _t_; para a Conab vale a data de divulgação pública, e data só conhecida pelo mês usa o último dia do mês com marca de data aproximada.
- **FR-008**: O sistema MUST definir a lista de 15 variáveis da base de produção sem alterar a lista de 13 variáveis da Fase B, e MUST gravar o modelo de produção e sua descrição (variáveis, hiperparâmetros, origem, data, SHA-256 dos dados de treino); a previsão MUST ler a lista de variáveis da descrição; o modelo e a descrição ficam em `dados/`, fora do Git, e um resumo versionado em `relatorio/tabelas/` (`modelo_producao_resumo_faseD.csv`) é o que o painel lê.
- **FR-009**: Se a produção ficar na base R, o modelo de produção MUST dar previsões idênticas às do modelo da variante com robusta nos 33 meses do teste.
- **FR-010**: O sistema MUST implementar a política de alertas do pré-registro (estados, limiares 0,40 e 0,65, A1 a A5, precedência de A1 e A3, A4 e A5 informativos, A5 inaplicável na estação seca) como função pura reutilizada pela previsão de produção e pelo painel.
- **FR-011**: O sistema MUST mostrar, como leitura não independente e sem ajustar limiares, como a política classificaria os 33 meses do teste com o modelo de produção.
- **FR-012**: O sistema MUST documentar as fontes da Conab em `docs/mapa-fontes-conab.md` e MUST manter a tabela de levantamentos das safras 2015 a 2026 com colunas de origem (url, página, SHA-256 do PDF) e de conferência, com 100% das linhas conferidas pelo autor e |arábica + conilon − total| ≤ 1,0 mil sacas.
- **FR-013**: O sistema MUST calcular `conab_var_prod_total` e `conab_bienal_arabica` conforme as definições do pré-registro, mais as colunas auxiliares, sem usar levantamento divulgado depois do mês.
- **FR-014**: O sistema MUST executar e gravar as validações da Conab (soma, ordem de datas, revisões entre levantamentos, levantamentos faltantes) sem falhar por revisões.
- **FR-015**: O sistema MUST coletar o NASA POWER para DOM_BASILIO, PIATA e BRUMADO, com os mesmos parâmetros e tratamento da coleta existente, registrar se dois pontos caem na mesma célula e incluir temperatura máxima só para exploração e painel.
- **FR-016**: O sistema MUST ler os dados históricos do INMET (estações A433 e A430, A425 opcional) tratando as variações de formato entre anos, agregar horário para diário (horário local) e diário para mensal, exigir pelo menos 80% das horas com registro de chuva para mês válido, e relatar completude por estação e ano.
- **FR-017**: O sistema MUST validar o NASA POWER contra o INMET (meses em comum, correlação da chuva mensal, correlação das anomalias e viés médio).
- **FR-018**: O sistema MUST calcular `chuva_anom_ba_l3` e `chuva_anom_ba_l6` (média simples de DOM_BASILIO e PIATA, anomalia contra a média do mês em 2015 a 2022, defasagens de 3 e 6 meses) com a mesma função das variáveis climáticas existentes.
- **FR-019**: O sistema MUST gerar o dataset da Fase D com todas as colunas e linhas do dataset mensal atual idênticas mais as colunas novas e as auxiliares, mesmas linhas (2016-01 a 2026-09), e imprimir os ausentes das colunas novas e em que linhas estão.
- **FR-020**: O sistema MUST produzir a análise exploratória da Fase D (produção por safra e bienalidade, variável da Conab contra o alvo, validação NASA POWER contra INMET, anomalias de chuva da Bahia) e as tabelas de produção por safra, alternância do arábica, correlações dos blocos com o alvo no treino e validação NASA POWER contra INMET.
- **FR-021**: O sistema MUST conferir os hashes da Fase B, reproduzir R dentro de 1e-4, avaliar R, R+C, R+B e R+C+B com as mesmas grades e desempate, aplicar a regra de decisão do pré-registro e gravar a decisão, a comparação das variantes, coeficientes e importâncias, erros por ano e tipo e a figura de comparação, restaurando a configuração ao fim.
- **FR-022**: O sistema MUST prever um mês escolhido (padrão: o último com todas as variáveis de produção) com classe e probabilidade de alta do RF final e da logística, o modelo de 13 variáveis como referência, drift das variáveis de produção, estado e alertas, e MUST imprimir lado a lado a previsão da Fase C e a de produção para 2026-09.
- **FR-023**: O painel MUST permanecer só leitura, com as abas e conteúdos descritos na US6, MUST NOT recomendar compra, venda, segurança ou estocagem, e MUST NOT mostrar dados da propriedade da família.
- **FR-024**: Mensagens de erro MUST NOT expor caminhos da máquina.
- **FR-025**: Arquivos com acentos MUST ser gravados em UTF-8.
- **FR-026**: Dependência nova (inclusive biblioteca de leitura de PDF) MUST exigir aprovação prévia do autor e registro no arquivo de versões fixadas; sem ela, a tabela da Conab é transcrita à mão e conferida. O plano B da Conab (série histórica) MUST exigir aprovação explícita e ser marcado como aproximação.
- **FR-027**: As etapas de coleta da Conab e do INMET MUST ter modo sem download que processa só arquivos já presentes, e duas rodadas das etapas novas a partir do novo snapshot MUST produzir saídas byte a byte iguais.
- **FR-028**: Os testes novos MUST NOT tocar em arquivos reais de `dados/` e MUST cobrir as regras listadas na US8.
- **FR-029**: O sistema MUST parar e perguntar ao autor nos casos: dependência nova, valor da Conab ilegível ou divergente ou sem data, plano B da Conab, estação do INMET com menos de 50% de meses válidos em 2015 a 2022, reprodução de R ou da Fase B divergindo mais de 1e-4, qualquer hash da Fase C que mude, e conflito entre regra do prompt e constituição ou código.
- **FR-030** (opcional, US7): A atualização de dados MUST ser só por acréscimo, em pasta própria, sem tocar no snapshot, com tabela de revisões das fontes.
- **FR-031**: O sistema MUST registrar correções e desvios em `docs/registro-de-correcoes.md`, atualizar o README com a seção "Fase D" e entregar `docs/pacote-de-retorno-faseD.md` na estrutura da seção 9 do prompt.

### Key Entities

- **Levantamento da Conab**: estimativa de safra divulgada em uma data; atributos: safra, número do levantamento, data de divulgação (e se aproximada), produção atual e anterior (total, arábica, conilon; Bahia total e arábica), origem (url, página, SHA-256 do PDF) e conferência.
- **Estado do mês**: classificação do mês em "tendência de queda", "tendência de alta" ou "sem indicação", derivada da probabilidade de alta, de drift, divergência entre modelos e alertas.
- **Alerta**: código (A1 a A5), texto, valor medido e se muda o estado (A1, A2 e A3) ou é só informativo (A4 e A5).
- **Ponto/estação climática**: DOM_BASILIO, PIATA e BRUMADO (NASA POWER); A433, A430 e, opcional, A425 (INMET); com completude e validação.
- **Bloco de variáveis**: C (2 variáveis da Conab) ou B (2 variáveis de chuva da Bahia), acrescidas à base R de 15 variáveis.
- **Variante**: R, R+C, R+B ou R+C+B; tem notas de CV, métricas de teste (não independentes), coeficientes e importâncias.
- **Modelo de produção**: RF de classificação final e logística de comparação, com descrição da lista de variáveis, hiperparâmetros, origem, data e SHA-256 dos dados de treino.
- **Regra de decisão dos blocos**: limiar 0,03 na nota agrupada de CV (macro-F1), com precedências pré-registradas.
- **Pacote de retorno**: documento final com resultados, verificações, saídas e dúvidas para o relatório.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-D01**: Os 53 testes da Fase C passam sem mudança e os 56 arquivos da reprodução da Fase C têm hash idêntico ao de `docs/hashes-faseC.txt`.
- **SC-D02**: Os 3 arquivos da Fase B continuam idênticos: `validacao_cruzada.csv` (eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582), `hiperparametros_escolhidos.csv` (4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88) e `modelos_treinados.joblib` (36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44).
- **SC-D03**: R reproduz os números de partida da variante com robusta (notas de CV e métricas de teste) dentro de 1e-4.
- **SC-D04**: Nenhum mês usa levantamento da Conab divulgado depois dele, comprovado por teste automatizado.
- **SC-D05**: A tabela de levantamentos tem 100% das linhas conferidas e |arábica + conilon − total| ≤ 1,0 mil sacas em todas as linhas.
- **SC-D06**: A completude por estação do INMET e por ano e a validação do NASA POWER contra o INMET estão relatadas.
- **SC-D07**: A decisão dos blocos sai da regra pré-registrada, sem uso do teste.
- **SC-D08**: Todos os testes, antigos e novos, passam; o total é informado.
- **SC-D09**: A partir do novo snapshot de `dados/brutos/` (sem o cache dos ZIPs do INMET), sem baixar nada e sem usar a rede, duas rodadas das etapas novas deixam as tabelas (inclusive `modelo_producao_resumo_faseD.csv`), as figuras e o `modelo_producao.joblib` byte a byte iguais; no `modelo_producao.json`, só `data_geracao` pode diferir. Se o `joblib` não for estável, o motivo é explicado.
- **SC-D10**: O pacote de retorno está completo (21 itens da seção 9 do prompt, com as 3 ressalvas no topo).
- **SC-D11**: O painel abre sem exceção em verificação automática, responde ao teste de saúde do servidor e nenhuma tela contém recomendação de compra, venda ou estocagem nem dado da propriedade da família.
- **SC-D12**: Todo resultado é relatado, inclusive "nenhum bloco entrou", sinais contrários ao esperado e lacunas das fontes.

## Assumptions

- A coleta da Conab depende do autor: ele monta a lista de boletins e datas de divulgação e confere a tabela contra os PDFs. Se faltar um dado, o trabalho para e pergunta, sem preencher valor.
- A aprovação do `pdfplumber` foi dada pelo autor em 2026-12-11; a extração só produz rascunho e a conferência contra o PDF continua obrigatória (`conferido = sim`). O plano B da Conab (série histórica) segue dependendo de aprovação explícita.
- A Fase D acontece sob a constituição v1.3.0, que torna a variante com robusta o modelo de produção e o teste não decisório; o snapshot de `dados/brutos/` de 2026-11-28 continua a referência das Fases B e C e um snapshot novo é guardado pelo autor, fora do repositório, ao fim da fase.
- As coordenadas, o período de cobertura e as estações do INMET seguem a seção 6.2 do prompt; a estação de Piatã aparece em pane no catálogo do INMET, então lacunas são esperadas e serão relatadas.
- O INMET anual de 2026 cobre até 2026-06; meses posteriores nunca alimentam o modelo.
- A Bahia responde por cerca de 7% da produção nacional (Conab, 2º levantamento de 2026), por isso a expectativa registrada para H8 é de ganho nulo na validação cruzada; o uso principal desses dados é o alerta local.
- O teste (33 linhas, cerca de 3 janelas independentes) já foi lido nas Fases B e C; a avaliação independente do modelo de produção só pode vir do monitoramento prospectivo.
- O painel mostra só dados regionais públicos; nenhum dado da propriedade da família é coletado ou mostrado.
- A atualização por acréscimo (US7) é opcional e fica fora do escopo mínimo da fase.
- Detalhes de implementação (nomes de scripts, estrutura de módulos, bibliotecas) pertencem ao plano técnico (seção 6 do prompt, para o `/speckit.plan`), não a esta especificação.
