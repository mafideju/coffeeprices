# Pré-registro da Fase D

Projeto Café do Autista. Texto da seção 3 de `docs/prompt_copilot_faseD.md`, gravado e commitado antes de qualquer cálculo que envolva o alvo. Constituição v1.3.0.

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

### 3.6 Adendo de 2026-12-11 (antes de qualquer cálculo com o alvo)

Definições operacionais que o texto das seções 3.1 a 3.5 não fixava. Nada do texto anterior foi alterado.

- **a. Idade do levantamento da Conab (A4).** `conab_meses_desde_divulgacao` conta meses de calendário entre o mês da `data_divulgacao` do levantamento usado e o mês da previsão. O A4 da Conab dispara com mais de 6.
- **b. Atraso do clima da Bahia (A4).** Meses de calendário entre o último mês com dado da Bahia e o mês da previsão. O A4 do clima dispara com mais de 2.
- **c. Desvio padrão.** O z do A5 e o z do drift (A1) usam desvio padrão populacional (`ddof = 0`), como no script 16.
- **d. Janela do A5.** Os 3 últimos meses com dado da Bahia até o mês da previsão; o painel mostra quais meses são. A climatologia é a mesma janela de 3 meses de calendário em cada ano, só com janelas inteiras dentro de 2015-01 a 2022-12 (quando a janela cruza a virada do ano, são 7 janelas). O z e a regra da estação seca (média climatológica menor que 0,5 mm/dia) são calculados por ponto, DOM_BASILIO e PIATA.
- **e. Divergência (A3).** A classe de cada modelo é a do `predict()`, com limiar 0,5; os limiares 0,40 e 0,65 valem só para o estado.

### 3.7 Adendo 2 de 2026-12-11 (antes de qualquer cálculo com o alvo na Fase D)

Confirmações do autor sobre pontos que o texto das seções 3.1 a 3.6 deixava em aberto. Nada do texto anterior foi alterado.

- **a. Janela do A5.** São 3 meses de calendário consecutivos que terminam no último mês com dado do ponto (DOM_BASILIO ou PIATA), até o mês da previsão. Se faltar algum dos 3 meses, o A5 daquele ponto não é calculado e o painel avisa, sem preencher.
- **b. Atraso do clima (A4).** Vale o mês mais antigo entre o último mês com dado de DOM_BASILIO e o de PIATA, ou seja, o ponto mais atrasado.
- **c. Fonte do clima da Bahia.** O clima da Bahia do A4 e do A5 vem do NASA POWER. O INMET serve só para a validação e para a aba de contexto do painel.
- **d. Média de DOM_BASILIO e PIATA.** A média exige os dois pontos no mês (`skipna=False`). Se um faltar, a média do mês fica ausente.
- **e. Modo `--offline`.** Nunca usa a rede. Lê primeiro `dados/brutos/inmet/` (que está no snapshot) e, só se faltar, extrai dos ZIPs do cache. A reprodução (SC-D09) tem de passar só com o snapshot, sem o cache.
