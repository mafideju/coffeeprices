# Pacote de retorno da Fase D

Documento de retorno enxuto para o chat de metodologia e relatório. Os dados e resultados abaixo foram transcritos das saídas e tabelas existentes no repositório, sem recalcular métricas.

> **Ressalvas obrigatórias:** toda métrica do teste da Fase D é leitura não independente: o teste de 2023 em diante já foi visto e a escolha da variante com robusta é posterior a ele. O teste tem 33 linhas, cerca de 3 janelas independentes de 12 meses sobrepostas. As previsões são indicativas, não recomendações. As capturas 25 e 26 continuam pendentes do autor.

## 1. Resumo por ponto da avaliação

| Ponto | Feito e resultado principal |
|---|---|
| Conab (H1/H5) | 45 levantamentos, todos marcados `conferido = sim`; 2015/3 sem fonte e excluído. H1 teve sinal negativo; H5, positivo, contrário ao esperado. A série é curta: 8 trocas de sinal em 11 variações anuais do arábica. |
| Clima da Bahia (H8) | NASA POWER para DOM_BASILIO e PIATA; os pontos não compartilham a mesma célula. INMET usado para validação/contexto, não como preditor. Os sinais H8 estimados foram positivos, contrários ao esperado. |
| Dataset | 129 linhas, 2016-01 a 2026-09, 61 colunas. As 53 colunas anteriores mantêm os valores; as 4 variáveis novas e 4 auxiliares têm zero ausências. |
| Blocos | RF, macro-F1 agrupado de CV: R 0,6453; R+C 0,6486; R+B 0,6453; R+C+B 0,6975. Regra pré-registrada: nenhum bloco isolado supera R em mais de 0,03; produção permanece R (15 variáveis). |
| Previsão 2026-09 | Variante de produção R: probabilidade de alta 0,1564, classe queda, estado “tendência de queda”, sem alertas. Fase C (13 variáveis): 0,1638. |

## 2. Reprodução

**Resultados registrados:**

- **SC-D01:** `docs/saidas-faseD/saida_vc_final.txt` registra 56/56 hashes iguais da reprodução Fase C e 3/3 da Fase B; também registra zero linhas removidas de scripts/config. Os arquivos originais dos 53 testes permanecem intactos no diff desde `2fcd674`; os 53/53 testes passaram em execução separada. A suíte completa teve 277 testes. Os logs correspondentes são `saida_pytest_v.txt`, `hashes_antes_pytest.txt` e `hashes_depois_pytest.txt`; os 149 arquivos em `dados/` e `relatorio/tabelas/` ficaram idênticos antes/depois.
- **SC-D02:** três hashes Fase B antes/depois iguais: `validacao_cruzada.csv` `eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582`; `hiperparametros_escolhidos.csv` `4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88`; `modelos_treinados.joblib` `36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44`.
- **SC-D03:** `saida_21.txt` registra, para R, 11 métricas dentro de 1e-4 e 18 valores idênticos a `sensibilidade_robusta.csv`. Os números estão na seção 10.
- **SC-D09:** duas rodadas offline em checkout isolado, com rede bloqueada e sem cache INMET, registradas nos logs atualizados `saida_sc_d09_rodada1.txt` e `saida_sc_d09_rodada2.txt`. Em ambas, o manifesto SHA-256 atualizado é `a14ada7b119f4e8f6a423bdfe27c3f0b926bd5b837a8a7af613f8dea9c14132b`: os 26 arquivos comparados ficaram idênticos byte a byte e o JSON também foi comparado após remover apenas `data_geracao` e normalizar. Hash de `modelo_producao.joblib`: `fa860ebfb4a0d288d8699afd3e0ffa7db722c8518d58dc31d83564c6cffe3721`. Os logs contêm os hashes por rodada.
- **Comparação com os originais:** dos 26 arquivos reproduzidos, os outros 25 são byte a byte iguais aos originais. Apenas `politica_alertas_teste.csv` difere: no checkout isolado, seu SHA-256 é `882b57ade657fb9e79d1b031a26034707b6985cf4602f93f5c4a056a5ee3e9f3`, contra `6786049bef541cc5ee9e93d6d4cd44d445798a803076178c9d3cc38618f1b2b9` no original, devido a CRLF no checkout versus LF no original. O script 21 compara o conteúdo normalizado; nenhuma rodada alterou a política, que permaneceu estável entre as duas rodadas. Detalhes em `docs/registro-de-correcoes.md`.
- A cópia isolada foi criada a partir do checkout e dos dados locais; isso não afirma que o autor tenha salvo um snapshot externo.
- Saídas de hashes antes/depois e logs integrais: [`docs/saidas-faseD/`](saidas-faseD/), arquivos `hashes_antes_pytest.txt`, `hashes_depois_pytest.txt`, `saida_vc_final.txt` e os dois `saida_sc_d09_rodada*.txt`.

## 3. Pré-registro (cópia integral)

Cópia de `docs/preregistro-faseD.md`. O registro de correções informa os commits `2fcd674` (pré-registro inicial), `f32e310` (adendo 3.6) e `884d5e1` (adendo 3.7), todos datados de 2026-12-11. O SHA-256 do arquivo do pré-registro não aparece nas evidências documentais disponíveis.

Nota de execução: as referências a “snapshot” abaixo reproduzem o pré-registro; as rodadas foram feitas em cópia isolada do checkout com os dados locais, sem cache INMET e com rede bloqueada. Não se afirma que o autor tenha salvo um snapshot externo.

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

## 4. Mapa das fontes da Conab (cópia integral)

Cópia de `docs/mapa-fontes-conab.md`, conferido em 2026-12-11.

# Mapa das fontes da Conab (Fase D, T029)

Conferido em 2026-12-11, a partir das páginas e dos arquivos que o script `src/17_conab_levantamentos.py` conseguiu abrir. O que não foi conferido fica como **lacuna**; nada aqui é suposição.

## 1. Boletim "Acompanhamento da safra brasileira de café" (fonte principal)

| Item | Situação |
|---|---|
| Período | Levantamentos de 2015/1 a 2026/3 listados pelo autor em `dados/brutos/conab/boletins.csv` (46 linhas; o 2º levantamento de 2020 não existe, foi cancelado pela pandemia segundo a nota do autor) |
| Frequência | Quadrimestral: a página da Conab diz que os boletins saem quatro vezes por ano |
| Granularidade | Brasil e UF; café total, arábica e conilon |
| Acesso | `sbicafe.ufv.br` (22 linhas, 2015 a 2021); `www.gov.br/conab` (15 linhas); `antigo.conab.gov.br` (3 linhas: 2021/3, 2021/4 e 2022/1); cópias do Internet Archive (`web.archive.org`, 5 linhas: 2015/2, 2015/4, 2022/2, 2022/3 e 2022/4); 2015/3 sem url (46 = 22 + 15 + 5 + 3 + 1) |
| Formato | PDF; conferidos 8 arquivos que começam com `%PDF-` |
| Tabelas usadas | "TABELA 1 – Comparativo de área em produção, produtividade e produção de café total", "TABELA 2 – Café arábica" e "TABELA 3 – Café conilon". A numeração e o texto dos títulos variam por época (2015 a 2020: "Tabela 21", "Tabela 4" etc., em minúsculas; 2021 em diante: maiúsculas). Em 2021/2 e 2022/2 só existe a tabela de café total. Os levantamentos de janeiro (2015 a 2021) trazem a safra atual como faixa inferior/superior (13 colunas), e 2022/3 tem colunas desalinhadas: o extrator deixa essas células vazias para o autor |
| Uso no projeto | Produção em mil sacas (safra atual e anterior) para as variáveis `conab_var_prod_total` e `conab_bienal_arabica`, aplicadas pela regra "as-of" da data de divulgação (`conab_asof.py`) |
| Data de divulgação | Vem da curadoria do autor (`boletins.csv`, colunas `data_divulgacao`, `data_aproximada` e `fonte_da_data`); nunca da data impressa no boletim |

### Acesso em 2026-12-11 (execuções da T036)

Com o `boletins.csv` de SHA-256 `5e3d959f...` (46 linhas): **42 PDFs baixados**, todos começando com `%PDF-` e com o SHA-256 gravado em `pdf_manifesto.csv`, e **4 faltantes**.

| Origem | Resultado |
|---|---|
| SBICafé (UFV), coleção "CONAB - Acompanhamento da Safra Brasileira" (2014-01 a 2021-05), 22 linhas | PDFs baixados e conferidos; nenhuma página de verificação contra robôs apareceu |
| `www.gov.br/conab`, 15 linhas | PDFs baixados e conferidos |
| Internet Archive (`web.archive.org`), 5 linhas (2015/2, 2015/4, 2022/2, 2022/3, 2022/4) | PDFs baixados e conferidos (o de 2022/2 tem cerca de 27 MB) |
| `antigo.conab.gov.br` | Falha de verificação do certificado TLS (a verificação não foi desligada), 3 linhas: 2021/3, 2021/4 e 2022/1 |
| Sem url | 2015/3 (fora da cobertura mínima) |

Faltantes: 2015/3 (sem nenhuma fonte; fica fora do `conab_levantamentos.csv` e é listada como levantamento faltante) e 2021/3, 2021/4 e 2022/1, cuja fonte alternativa são as tabelas de dados oficiais da Conab (.xls) em `dados/brutos/conab/tabelas_xls.csv`: baixadas para `dados/brutos/conab/xls/`, com assinatura `d0cf11e0a1b11ae1` e SHA-256 conferidos. O autor transcreve essas três linhas na T038.

## 2. Séries históricas da Conab (`CafeTotalSerieHist.xls`, `CafeArbicaSerieHist.xls`, `CafeConilonSerieHist.xls`)

| Item | Situação |
|---|---|
| Existência da página | A página `.../safras/series-historicas/cafe` existe (publicada em 07/05/2025, 14h59) |
| Período, frequência, granularidade, formato e nomes dos arquivos | **Lacuna**: o conteúdo da página não pôde ser lido nesta coleta, então não foi conferido |
| Uso no projeto | Só plano B para os levantamentos (decisão do autor, com aprovação explícita; seção 10 do prompt). Não é usada em nenhum cálculo |

## 3. Repositório SBICafé da UFV e demais fontes

| Item | Situação |
|---|---|
| SBICafé (UFV) | Repositório da UFV com a coleção "CONAB - Acompanhamento da Safra Brasileira" (2014-01 a 2021-05); fonte dos boletins de 2015 a 2021 no `boletins.csv` (22 linhas, domínio `sbicafe.ufv.br`). Acessado e conferido em 2026-12-11 |
| `www.sapc.embrapa.br` | Os endereços antigos nesse domínio não abriram na primeira coleta e não estão mais no `boletins.csv` atual |
| Notícias usadas só para a data de divulgação | Listadas linha a linha na coluna `fonte_da_data` de `boletins.csv`; servem apenas para a data pública, nunca para valores de produção |

## 4. Resultado da extração e da conferência (T034 a T039)

- 45 levantamentos: 42 PDFs (pdfplumber) e 3 `.xls` oficiais (xlrd: 2021/3, 2021/4 e 2022/1). 2015/3 fica de fora (fora da cobertura mínima).
- Conferência **automática**: obrigatórias preenchidas; arábica + conilon = total (±1,0); o `anterior` contra o último levantamento da safra anterior só registra a revisão. 45 de 45 com `conferido = sim`.
- Faixa inferior/superior (janeiros, 2015/2, 2015/4 e 2021/3): ponto médio. Desde 2022 a Conab publica valor único (2022/1: coluna "inferior" da planilha).
- 2021/2 e 2022/2: arábica e conilon do texto (p. 10, 26 e 28/29); anterior de arábica e de conilon vazios.
- 2021/3 e 2021/4: soma do anterior −29,9 aceita (arábica 2020: 48737,2 na planilha contra 48767,1 nos boletins 2020/4 e 2021/1).

Os levantamentos conferidos da Conab estão versionados; as 45 linhas integrais estão no Anexo A deste pacote.

## 5. Conab: dados, validação, revisões e datas

O arquivo agregado `relatorio/tabelas/conab_producao_por_safra.csv` contém 12 linhas; as linhas completas dos levantamentos e da validação constam no Anexo A.

| Safra | Lev. | Divulgação | Total (mil sacas) | Arábica | Conilon | Bahia total | Bahia arábica | Var. total % |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 2015 | 4 | 2015-12-17 | 43235,0 | 32048,3 | 11186,7 | 2345,7 | 1162,1 | — |
| 2016 | 4 | 2016-12-22 | 51369,2 | 43382,2 | 7987,0 | 2093,3 | 1267,2 | 18,813924 |
| 2017 | 4 | 2017-12-21 | 44970,0 | 34249,1 | 10720,9 | 3358,0 | 978,0 | -12,457270 |
| 2018 | 4 | 2018-12-18 | 61657,8 | 47483,9 | 14173,9 | 4550,2 | 1880,2 | 37,108739 |
| 2019 | 4 | 2019-12-17 | 49309,3 | 34296,3 | 15013,0 | 3000,0 | 1200,0 | -20,027474 |
| 2020 | 4 | 2020-12-17 | 63077,9 | 48767,1 | 14310,8 | 3986,7 | 1866,7 | 27,922927 |
| 2021 | 4 | 2021-12-16 | 48652,31 | 32207,01 | 16445,3 | 3813,4 | 1534,65 | -22,869484 |
| 2022 | 4 | 2022-12-15 | 50920,1 | 32720,8 | 18199,3 | 3604,0 | 1270,5 | 4,661218 |
| 2023 | 4 | 2023-12-14 | 55072,3 | 38904,9 | 16167,4 | 3396,7 | 1107,6 | 8,154344 |
| 2024 | 4 | 2025-01-21 | 54215,1 | 39598,4 | 14616,7 | 3067,4 | 1116,8 | -1,556499 |
| 2025 | 4 | 2025-12-04 | 56535,3 | 35763,1 | 20772,2 | 4434,5 | 1144,5 | 4,279620 |
| 2026 | 3 | 2026-09-24 | 67606,0 | 48213,0 | 19393,0 | 4488,2 | 1188,2 | 19,581925 |

No registro da validação: 45 chaves únicas/conferidas, 45 datas ordenadas, 45 somas arábica+conilon válidas; 42 relatos de revisão total e 40 de revisão de arábica; faltantes relatados 2015/3 e 2020/2 (sem levantamento). As revisões não invalidam dados. O plano B de séries históricas não foi usado.

## 6. Saídas completas dos scripts 17 e 18

As transcrições completas já existentes são os arquivos abaixo (preservados em vez de duplicar centenas de linhas):

- Script 17: [`saida_17.txt`](saidas-faseD/saida_17.txt), [`saida_17_extrair.txt`](saidas-faseD/saida_17_extrair.txt), [`saida_17_conferir.txt`](saidas-faseD/saida_17_conferir.txt), [`saida_17_offline.txt`](saidas-faseD/saida_17_offline.txt).
- Script 18: [`saida_18.txt`](saidas-faseD/saida_18.txt), [`saida_18_offline.txt`](saidas-faseD/saida_18_offline.txt).

Resumo observado: extração inicial 45 linhas (43 com as 10 células lidas, 2 parciais); na conferência final 45/45 com `conferido = sim`, sem reprovadas. 2021/2 e 2022/2 usaram valores de produção transcritos do texto dos boletins. Saída 18: NASA POWER tem 142 meses por ponto, 2015-01 a 2026-10; DOM_BASILIO e BRUMADO são idênticos (mesma célula), PIATA é diferente. Completude INMET 2015–2022: A425 84/96 (87,5%), A430 89/96 (92,7%), A433 90/96 (93,8%).

## 7. Clima da Bahia

| Estação INMET | Ponto NASA POWER | Meses comuns | Período comum | Correlação chuva | Correlação anomalia | Viés POWER − INMET (mm/dia) |
|---|---|---:|---|---:|---:|---:|
| A433 | BRUMADO | 124 | 2015-01 a 2025-10 | 0,877477 | 0,840999 | +0,255760 |
| A430 | PIATA | 111 | 2015-01 a 2024-10 | 0,720313 | 0,657408 | +0,201312 |

BRUMADO e DOM_BASILIO são a mesma célula NASA POWER; validação A433 × BRUMADO também representa esse ponto. A425 (Vitória da Conquista) é estação de contexto/completude. Estações e completude por ano estão em `relatorio/tabelas/inmet_completude.csv`. Figuras 22 e 23: `relatorio/figuras/22_validacao_power_inmet.png` e `23_chuva_bahia_anomalias.png`.

## 8. Saída completa do script 19

Saída integral: [`docs/saidas-faseD/saida_19.txt`](saidas-faseD/saida_19.txt).

```text
Linhas: 129 (2016-01 a 2026-09); as 53 colunas antigas são idênticas às de dataset_mensal.csv.
SC-D04: para todo mês, conab_data_divulgacao_ref <= último dia do mês.
As 4 colunas auxiliares da Conab não estão em nenhuma lista de variáveis.

Ausentes nas colunas novas (nada é preenchido):
  conab_var_prod_total             0
  conab_bienal_arabica             0
  chuva_anom_ba_l3                 0
  chuva_anom_ba_l6                 0
  conab_safra_ref                  0
  conab_lev_ref                    0
  conab_data_divulgacao_ref        0
  conab_meses_desde_divulgacao     0

Gravado: dataset_mensal_faseD.csv (129 linhas, 61 colunas).
                      count    mean      min      max
conab_var_prod_total  129.0  4.6576 -25.9308  37.1087
conab_bienal_arabica  129.0  0.2403  -1.0000   1.0000
chuva_anom_ba_l3      129.0 -0.1790  -3.9962   8.5425
chuva_anom_ba_l6      129.0 -0.1628  -3.9962   8.5425
```

## 9. Script 20 e tabelas da análise exploratória

Saídas integrais das rodadas: [`saida_20_rodada1.txt`](saidas-faseD/saida_20_rodada1.txt) e [`saida_20_rodada2.txt`](saidas-faseD/saida_20_rodada2.txt). Quatro tabelas e quatro figuras tiveram SHA-256 idêntico nas três execuções do script 20, segundo `docs/registro-de-correcoes.md`.

Tabelas relevantes (valores completos nas fontes CSV): `conab_producao_por_safra.csv`, `conab_alternancia_arabica.csv`, `correlacao_blocos_alvo_treino.csv`, `validacao_power_inmet.csv`; ver também as tabelas descritivas e figuras 20–23 em `relatorio/`. Correlação de Pearson no treino (72 meses):

| Variável | Bloco | r com alvo alta | r com alvo acum. 12m |
|---|---|---:|---:|
| `conab_var_prod_total` | C | -0,1004 | -0,2914 |
| `conab_bienal_arabica` | C | +0,1140 | -0,1179 |
| `chuva_anom_ba_l3` | B | +0,0525 | +0,0015 |
| `chuva_anom_ba_l6` | B | +0,0215 | +0,1085 |

Alternância do arábica: 8 trocas em 11 variações anuais; o próprio CSV qualifica o resultado como indicativo, por haver poucas safras e ciclos.

## 10. Script 21: avaliação dos blocos e métricas

Saída completa: [`docs/saidas-faseD/saida_21.txt`](saidas-faseD/saida_21.txt). Configuração de CV: `TimeSeriesSplit(n_splits=3, test_size=12, gap=12)`. Treino 72 meses, teste 33 meses; treino de 24 observações na primeira divisão foi marcado instável.

| Variante | Macro-F1 RF CV | Diferença para R | Decisão |
|---|---:|---:|---|
| R, 15 variáveis | 0,6453 | — | Produção |
| R+C, 17 variáveis | 0,6486 | +0,0033 | Não entra |
| R+B, 17 variáveis | 0,6453 | +0,0000 | Não entra |
| R+C+B, 19 variáveis | 0,6975 | +0,0522 | Não entra: os blocos isolados não passaram a regra |

Comparação de métricas R com os valores de referência Fase C, todas dentro de 1e-4: CV macro-F1 RF 0,6453; CV logística 0,7498; CV RMSE Ridge 31,2784; CV RMSE RF regressão 34,6379; teste RF macro-F1 0,6330, acurácia balanceada 0,6478, acurácia 0,6667, F1 alta 0,7442, AUC 0,7391; teste RMSE Ridge 32,2740 e RF regressão 27,3014. 18 valores iguais a `sensibilidade_robusta.csv`.

| Hipótese/variável | Variante | Coef. logística padronizado | Importância RF | Sinal esperado | Resultado |
|---|---|---:|---:|---|---|
| H1 `conab_var_prod_total` | R+C | -0,617214 | 0,059814 | negativo | confere |
| H5 `conab_bienal_arabica` | R+C | +0,261464 | 0,000794 | negativo | não confere |
| H8 `chuva_anom_ba_l3` | R+B | +0,186764 | 0,009129 | negativo | não confere |
| H8 `chuva_anom_ba_l6` | R+B | +0,107472 | 0,004496 | negativo | não confere |
| H1 `conab_var_prod_total` | R+C+B | -0,615744 | 0,051316 | negativo | confere |
| H5 `conab_bienal_arabica` | R+C+B | +0,245060 | 0,005944 | negativo | não confere |
| H8 `chuva_anom_ba_l3` | R+C+B | +0,204425 | 0,004839 | negativo | não confere |
| H8 `chuva_anom_ba_l6` | R+C+B | +0,052631 | 0,004979 | negativo | não confere |

Tabelas completas: `comparacao_blocos_faseD.csv`, `coeficientes_importancias_faseD.csv`, `erros_producao_faseD.csv`, `decisao_blocos_faseD.txt`. Há 14 erros relatados na Fase C, concentrados nos episódios 2023 e 2025. Não extrapolar os coeficientes: o teste não é independente.

## 11. Script 22 e previsão

Saídas completas disponíveis: [`saida_22_2026-09.txt`](saidas-faseD/saida_22_2026-09.txt) e [`saida_22.txt`](saidas-faseD/saida_22.txt). O primeiro contém o resultado para 2026-09; não há nesta documentação uma saída confirmada para um mês posterior.

Em 2026-09, previsão indicativa para 2026-10 a 2027-09: RF de produção P(alta)=0,1564, logística 0,1096 e RF Fase B 0,1638; classe “queda”, estado “tendência de queda”, nenhum alerta. A5: z -0,36 em DOM_BASILIO e -0,26 em PIATA. Atraso do clima e idade da Conab: zero meses. Todas as 15 variáveis de drift ficaram abaixo do limiar |z| > 3. Tabelas em `relatorio/tabelas/previsao_producao_2026-09.csv`, `alertas_2026-09.csv`, `monitoramento_drift_producao_2026-09.csv`, `contexto_conab_2026-09.csv` e `contexto_chuva_bahia_2026-09.csv`.

## 12. Política de alertas nos 33 meses do teste

Arquivo completo por mês, com P(alta), estado, alertas, classe real e resultado: [`relatorio/tabelas/politica_alertas_teste.csv`](../relatorio/tabelas/politica_alertas_teste.csv). R permaneceu em produção, portanto a política final da US2 foi mantida idêntica; o registro de correções informa SHA-256 `6786049bef541cc5ee9e93d6d4cd44d445798a803076178c9d3cc38618f1b2b9`. Todos os resultados nessa tabela são “leitura não independente”.

| Mês | P(alta) | Estado | Alertas | Resultado |
|---|---:|---|---|---|
| 2023-01 | 0,1747 | tendência de queda | — | acerto |
| 2023-02 | 0,1370 | tendência de queda | — | acerto |
| 2023-03 | 0,1393 | tendência de queda | — | acerto |
| 2023-04 | 0,3185 | tendência de queda | — | acerto |
| 2023-05 | 0,4053 | sem indicação | A2 | sem indicação |
| 2023-06 | 0,4291 | sem indicação | A2 | sem indicação |
| 2023-07 | 0,3298 | tendência de queda | — | erro |
| 2023-08 | 0,3399 | tendência de queda | — | erro |
| 2023-09 | 0,3428 | tendência de queda | — | erro |
| 2023-10 | 0,2747 | tendência de queda | — | erro |
| 2023-11 | 0,2290 | tendência de queda | — | erro |
| 2023-12 | 0,5757 | sem indicação | A2; A3 | sem indicação |
| 2024-01 | 0,6466 | sem indicação | A2 | sem indicação |
| 2024-02 | 0,5731 | sem indicação | A2 | sem indicação |
| 2024-03 | 0,6250 | sem indicação | A2 | sem indicação |
| 2024-04 | 0,8382 | sem indicação | A1 | sem indicação |
| 2024-05 | 0,8713 | sem indicação | A1 | sem indicação |
| 2024-06 | 0,9203 | sem indicação | A1 | sem indicação |
| 2024-07 | 0,9281 | sem indicação | A1 | sem indicação |
| 2024-08 | 0,9334 | sem indicação | A1 | sem indicação |
| 2024-09 | 0,9272 | sem indicação | A1 | sem indicação |
| 2024-10 | 0,9331 | sem indicação | A1 | sem indicação |
| 2024-11 | 0,9193 | sem indicação | A1 | sem indicação |
| 2024-12 | 0,9166 | sem indicação | A1 | sem indicação |
| 2025-01 | 0,9027 | sem indicação | A1 | sem indicação |
| 2025-02 | 0,8607 | sem indicação | A1 | sem indicação |
| 2025-03 | 0,8851 | sem indicação | A1 | sem indicação |
| 2025-04 | 0,8836 | sem indicação | A1 | sem indicação |
| 2025-05 | 0,8497 | sem indicação | A1 | sem indicação |
| 2025-06 | 0,7241 | sem indicação | A1 | sem indicação |
| 2025-07 | 0,4703 | sem indicação | A1; A2 | sem indicação |
| 2025-08 | 0,4807 | sem indicação | A1; A2; A3 | sem indicação |
| 2025-09 | 0,5490 | sem indicação | A1; A2 | sem indicação |

## 13. Painel e capturas

O painel é de leitura, compara variantes, mostra previsão, drift das 15 variáveis, contexto Conab/chuva, alertas e avisos fixos do pré-registro. O script 22 reporta, para 2026-09, estado de queda e nenhum alerta. Os textos completos e regras estão em `docs/preregistro-faseD.md` (cópia na seção 3). **Capturas 25 e 26 pendentes do autor; não foram criadas nem presumidas neste pacote.**

## 14. Testes

Comando registrado: `python -m pytest -v`. O log versionado é [`docs/saidas-faseD/saida_pytest_v.txt`](saidas-faseD/saida_pytest_v.txt). Suíte: 277 testes; inclui 53 testes originais da Fase C. Os hashes em `hashes_antes_pytest.txt` e `hashes_depois_pytest.txt` registram 149 arquivos em `dados/` e `relatorio/tabelas/` idênticos antes/depois.

Os módulos acrescentados na Fase D são `test_alertas.py`, `test_blocos.py`, `test_clima_bahia.py`, `test_conab_asof.py`, `test_conab_extracao.py`, `test_painel.py`, `test_prever_producao.py` e `test_producao.py`.

## 15. Tabelas novas

Conteúdo original em `relatorio/tabelas/`; valores são mantidos com a precisão gravada nos CSVs:

| Tabela | Conteúdo |
|---|---|
| `conab_producao_por_safra.csv` | 12 safras; copiada na seção 5 |
| `conab_alternancia_arabica.csv` | 12 safras; 8 trocas de sinal em 11 variações |
| `conab_conferencia_automatica.csv`, `conab_validacao.csv` | 225 verificações automáticas e 265 linhas de validação |
| `inmet_completude.csv`, `validacao_power_inmet.csv` | completude anual e validação por estação; resumo seção 7 |
| `correlacao_blocos_alvo_treino.csv` | 4 variáveis; valores seção 9 |
| `comparacao_blocos_faseD.csv` | 4 variantes; resumo seção 10 |
| `coeficientes_importancias_faseD.csv` | coeficientes/sinais/importâncias; linhas H1/H5/H8 seção 10 |
| `erros_producao_faseD.csv`, `decisao_blocos_faseD.txt` | erros e decisão |
| `modelo_producao_resumo_faseD.csv` | resumo versionado do modelo de produção |
| `previsao_producao_2026-09.csv`, `alertas_2026-09.csv`, `monitoramento_drift_producao_2026-09.csv` | previsão, estado/alertas e drift |
| `contexto_conab_2026-09.csv`, `contexto_chuva_bahia_2026-09.csv` | contexto apresentado no painel |

## 16. Figuras novas

Arquivos existentes: 20 `conab_producao_bienalidade.png`; 21 `conab_vs_alvo.png`; 22 `validacao_power_inmet.png`; 23 `chuva_bahia_anomalias.png`; 24 `comparacao_blocos_cv.png`. Figuras 25 e 26: **pendentes de captura pelo autor**.

## 17. Respostas para as seções do relatório

- **1.5 (H1/H5/H8):** H1 sinal negativo, conforme esperado; H5 e H8 positivos, contrários. Nenhum bloco individual entrou.
- **2.1–2.2:** fontes Conab/POWER/INMET descritas nas seções 4–7; variáveis novas e definições na seção 3. Dataset: 129 × 61.
- **2.3:** completude INMET na seção 7; revisões Conab são apenas relatadas, 9 revisões de safra anterior anotadas no registro; 2024/4 divulgado em 2025-01-21. Há lacunas 2015/3 e 2020/2; fonte alternativa `.xls` para 2021/3, 2021/4 e 2022/1.
- **2.4:** quatro tabelas e quatro figuras do script 20 tiveram hashes idênticos em três execuções; duas rodadas SC-D09 ficaram registradas, com 26 arquivos idênticos e manifesto indicado na seção 2.
- **3.2–3.3:** resultado indicativo; CV favorece R+C+B no total, mas regra de entrada individual deixa R. Métricas do teste não independentes.
- **4.2–4.3:** reproduções e desempenho estão nas seções 2 e 10; não interpretar como estimativa independente.
- **5.1–5.3:** classe/estado e probabilidade de 2026-09 na seção 11; texto de uso cauteloso e decisão humana na seção 3.
- **6.1:** decisão R e motivos nas seções 10–11.
- **6.2 (apoio à família):** painel informa contexto regional e avisos; nenhuma recomendação de compra, venda ou estocagem.
- **6.4:** tabelas/figuras listadas nas seções 15–16.
- **6.5:** saída do script 22 está na seção 11; próximo mês não confirmado nesta documentação.
- **Apêndice A:** scripts 17–22 e testes existentes em `docs/saidas-faseD/`; dependências listadas na seção 20.

## 18. Decisões, desvios e limitações

Fonte: `docs/registro-de-correcoes.md`. US7 opcional foi pulada por decisão do autor; a US8 foi enxuta. Os scripts 17/18 têm modo offline; 19–22 foram rodados normalmente nas rodadas registradas. A cópia isolada foi criada a partir do checkout e dos dados locais; não se afirma que o autor tenha salvo um snapshot externo. Não se desligou validação TLS. 2015/3 continua sem fonte; os levantamentos conferidos estão no Anexo A. Em 2021/2 e 2022/2 os dados anteriores de arábica/conilon não existem no texto e permanecem ausentes. Datas aproximadas e fonte ficam na curadoria do autor. NASA POWER repete a mesma célula para DOM_BASILIO e BRUMADO. O teste é pequeno, sobreposto e já visto; a escolha de robusta é posterior ao teste. Resultados de sinais e correlações são descritivos, não causais.

## 19. Commits da Fase D

O histórico da Fase D, na ordem real até a criação deste pacote, consta no Anexo D. As três versões pré-registradas são `2fcd674`, `f32e310` e `884d5e1`, todas de 2026-12-11.

## 20. Versões das bibliotecas

Versões disponíveis em `requirements-lock.txt` (não há versão de Python explicitada nessa saída):

| Pacote | Versão |
|---|---:|
| pandas | 3.0.6 |
| numpy | 2.5.3 |
| requests | 2.34.2 |
| matplotlib | 3.11.2 |
| openpyxl | 3.1.5 |
| scikit-learn | 1.9.1 |
| streamlit | 1.67.0 |
| pdfplumber | 0.11.10 |
| xlrd | 2.0.2 |
| pytest | 9.2.0 |

O lock completo inclui dependências transitivas; consultar o arquivo referenciado para a lista integral.

## 21. Dúvidas pendentes para metodologia e relatório

1. As capturas 25 e 26 continuam pendentes do autor.
2. Decidir como apresentar a limitação de 2015/3 sem fonte e as três tabelas oficiais usadas como fonte alternativa.
3. Manter explícitas as ressalvas de teste não independente, 33 observações (~3 janelas sobrepostas) e previsão apenas indicativa.
4. Confirmar no relatório se a tabela de política de alertas será reproduzida integralmente ou citada pelo arquivo CSV versionado.


## Anexo A. Levantamentos e validação completos

### `dados/brutos/conab/conab_levantamentos.csv`

```text
safra,levantamento,data_divulgacao,data_aproximada,prod_total,prod_total_anterior,prod_arabica,prod_arabica_anterior,prod_conilon,prod_conilon_anterior,prod_ba_total,prod_ba_total_anterior,prod_ba_arabica,prod_ba_arabica_anterior,url,pagina,sha256_pdf,conferido
2015,1,2015-01-13,não,45360.4,45341.6,33448.6,32305.5,11911.8,13036.2,2421.4,2371.3,1433.4,1331.3,https://sbicafe.ufv.br/server/api/core/bitstreams/ecfa09cd-9224-493a-aa44-125d0e8732e4/content,total-BRASIL:38;arabica-BRASIL:38;conilon-BRASIL:39;total-BA:38;arabica-BA:38,020864680073b06bce69693078b18691bc7fad2e1c2ab2d47abee15b07df0a94,sim
2015,2,2015-06-09,não,44251.6,45341.8,32906.2,32305.7,11345.4,13036.2,2380.1,2371.3,1196.5,1331.3,https://web.archive.org/web/20220714211229id_/https://www.conab.gov.br/info-agro/safras/cafe/boletim-da-safra-de-cafe/item/download/1180_8e9cae8899f2dd460048b00c5b67ff08,total-BRASIL:55;arabica-BRASIL:55;conilon-BRASIL:56;total-BA:55;arabica-BA:55,604e71c246fefd04096b2ac33774a2dfcfa1de79f43f0b5540437fbc62855b83,sim
2015,4,2015-12-17,não,43235.0,45639.2,32048.3,32603.1,11186.7,13036.2,2345.7,2371.3,1162.1,1331.3,https://web.archive.org/web/20220714211200id_/https://www.conab.gov.br/info-agro/safras/cafe/boletim-da-safra-de-cafe/item/download/1182_16f61eace1ae35314fd16ece456f16ae,total-BRASIL:55;arabica-BRASIL:56;conilon-BRASIL:56;total-BA:55;arabica-BA:56,9c873298b54a4bbceb73f31dd1c6154cf086160d23a4a6ad303c381124527ea4,sim
2016,1,2016-01-20,não,50535.0,43235.0,38802.3,32048.3,11732.7,11186.7,3137.4,2345.7,1301.6999999999998,1162.1,https://sbicafe.ufv.br/server/api/core/bitstreams/12b83f75-bfcd-4cca-ac23-8a72197f1657/content,total-BRASIL:56;arabica-BRASIL:57;conilon-BRASIL:57;total-BA:56;arabica-BA:57,9d84471be9c173099f3408fcafec38e9009bd373a518a40a35fc4c087d39f274,sim
2016,2,2016-05-24,não,49668.5,43235.0,40268.6,32048.3,9399.9,11186.7,2638.9,2345.7,1336.9,1162.1,https://sbicafe.ufv.br/server/api/core/bitstreams/98784427-db48-4cee-83fd-17d476f24c23/content,total-BRASIL:92;arabica-BRASIL:93;conilon-BRASIL:93;total-BA:92;arabica-BA:93,8f21d1e9b442690832a60a3839af58e9dd6b9f4743ec9882b22621483bed5657,sim
2016,3,2016-09-21,não,49640.0,43235.0,41285.8,32048.3,8354.2,11186.7,2095.0,2345.7,1268.9,1162.1,https://sbicafe.ufv.br/server/api/core/bitstreams/d925ba9f-f5b6-4cb3-9fca-3338c20e1a14/content,total-BRASIL:15;arabica-BRASIL:16;conilon-BRASIL:16;total-BA:15;arabica-BA:16,7dd2bd69d703ef825fa85c5aa9ddc0dc3da9ebbdfa43a153e1fe843f30ef773a,sim
2016,4,2016-12-22,não,51369.2,43235.2,43382.2,32048.5,7987.0,11186.7,2093.3,2345.9,1267.2,1162.3,https://sbicafe.ufv.br/server/api/core/bitstreams/136b6f94-d8ce-4f85-9749-b9d3028411d2/content,total-BRASIL:15;arabica-BRASIL:16;conilon-BRASIL:16;total-BA:15;arabica-BA:16,9dbad3797ae2b0b7f37ad3467f9ceaa5bb896497fdff8386200af401b7693ad1,sim
2017,1,2017-01-17,não,45579.95,51369.2,36447.4,43382.2,9132.55,7987.0,3059.1,2093.3,1328.9,1267.2,https://sbicafe.ufv.br/server/api/core/bitstreams/0397619e-9ba0-4f4b-b47a-0348951e5e36/content,total-BRASIL:20;arabica-BRASIL:22;conilon-BRASIL:24;total-BA:20;arabica-BA:22,cf2b9b8fd94df460ab3771838dc03c9c6a31f8138be1d3872c7337976d4a40f1,sim
2017,2,2017-05-18,não,45563.2,51369.2,35426.6,43382.2,10136.6,7987.0,2852.0,2093.3,1014.3,1267.2,https://sbicafe.ufv.br/server/api/core/bitstreams/31d5a890-7b60-46ae-9a0d-9b52fb41ff64/content,total-BRASIL:22;arabica-BRASIL:24;conilon-BRASIL:26;total-BA:22;arabica-BA:24,b1295f516698adff7aeaef4585bab80ec6a3dcd450f02af6077d3eecac0e9f4b,sim
2017,3,2017-09-21,não,44774.3,51369.2,34069.3,43382.2,10705.0,7987.0,3361.0,2093.3,981.0,1267.2,https://sbicafe.ufv.br/server/api/core/bitstreams/e295539a-84d7-47a2-b3e2-23873010ee21/content,total-BRASIL:22;arabica-BRASIL:24;conilon-BRASIL:26;total-BA:22;arabica-BA:24,a08fdd85c774fea8fee069eb3ad636758214a8d0e2ff1215ce87e305fa49d31f,sim
2017,4,2017-12-21,não,44970.0,51369.2,34249.1,43382.2,10720.9,7987.0,3358.0,2093.3,978.0,1267.2,https://sbicafe.ufv.br/server/api/core/bitstreams/4146468f-d9b3-4a99-8b3d-344323c132e0/content,total-BRASIL:22;arabica-BRASIL:24;conilon-BRASIL:26;total-BA:22;arabica-BA:24,8635bede362aae85ce25a722e5f188dd7b8b02e4083aa650219a2cba86935dc1,sim
2018,1,2018-01-18,não,56476.4,44970.0,43149.65,34249.1,13326.75,10720.9,4126.0,3358.0,1779.0,978.0,https://sbicafe.ufv.br/server/api/core/bitstreams/a91ce736-2af5-41d1-a3ee-20caf7a188cd/content,total-BRASIL:22;arabica-BRASIL:25;conilon-BRASIL:27;total-BA:22;arabica-BA:25,e48a324e74d40f8b625d8762326217900e6113688c5d03cef697fb5295cc9c3b,sim
2018,2,2018-05-17,não,58043.6,44970.0,44333.4,34249.1,13710.2,10720.9,4509.0,3358.0,1789.0,978.0,https://sbicafe.ufv.br/server/api/core/bitstreams/c0d14bf5-4510-49f6-8782-dcdcf93fc4f4/content,total-BRASIL:21;arabica-BRASIL:23;conilon-BRASIL:25;total-BA:21;arabica-BA:23,a36c4c0e7de92187fcfb2e2711de180a14b816447353dc3ca5578fc6f2bf979a,sim
2018,3,2018-09-18,não,59905.8,44970.0,45937.8,34249.1,13968.0,10720.9,4614.4,3358.0,1924.0,978.0,https://sbicafe.ufv.br/server/api/core/bitstreams/14652339-b1cf-4e79-8555-023d8d6151d6/content,total-BRASIL:21;arabica-BRASIL:23;conilon-BRASIL:25;total-BA:21;arabica-BA:23,9c1ff53cdf029c61281cd401ca5a4fbd740a3c70e47e1896f7689e53b0036547,sim
2018,4,2018-12-18,não,61657.8,44970.0,47483.9,34249.1,14173.9,10720.9,4550.2,3358.0,1880.2,978.0,https://sbicafe.ufv.br/server/api/core/bitstreams/00a70f50-7fe1-4540-9c2e-14b6a9230cd3/content,total-BRASIL:21;arabica-BRASIL:23;conilon-BRASIL:25;total-BA:21;arabica-BA:23,de17a56bce258c480c486d48f9f1e93fde67c5c057d04cfd12e9faa14e8981e2,sim
2019,1,2019-01-17,não,52482.4,61657.5,37138.15,47483.9,15344.25,14173.6,3560.1000000000004,4550.2,1173.8,1880.2,https://sbicafe.ufv.br/server/api/core/bitstreams/3d0296b2-95ec-4a73-9b3a-36b0706409df/content,total-BRASIL:21;arabica-BRASIL:23;conilon-BRASIL:25;total-BA:21;arabica-BA:23,b164992ed7f76ccaf532332aca840f842110e3081f34973d7b1f518b45e20211,sim
2019,2,2019-05-16,não,50916.6,61657.5,36981.5,47483.9,13935.1,14173.6,3036.5,4550.2,1236.5,1880.2,https://sbicafe.ufv.br/server/api/core/bitstreams/7ab2ee92-bbb7-4255-92bc-7e1ed5fad1aa/content,total-BRASIL:20;arabica-BRASIL:22;conilon-BRASIL:24;total-BA:20;arabica-BA:22,d959c6137fccd73f402922c7f9ea7b73c6826d981e8a0bf288db730a1c039d5f,sim
2019,3,2019-09-17,não,48991.8,61657.5,34467.3,47483.9,14524.5,14173.6,2800.0,4550.2,1200.0,1880.2,https://sbicafe.ufv.br/server/api/core/bitstreams/da4be9ba-705c-4025-8224-3b70a3deefcf/content,total-BRASIL:20;arabica-BRASIL:22;conilon-BRASIL:24;total-BA:20;arabica-BA:22,a65eafca50b4362369c102bae5fc701c9d90b7bb088acd476886fed71abfeb41,sim
2019,4,2019-12-17,não,49309.3,61657.5,34296.3,47483.9,15013.0,14173.6,3000.0,4550.2,1200.0,1880.2,https://sbicafe.ufv.br/server/api/core/bitstreams/b450edf9-021f-4c33-8b22-e06849d604cb/content,total-BRASIL:20;arabica-BRASIL:22;conilon-BRASIL:24;total-BA:20;arabica-BA:22,0e8918a79ebc1e9cc4f0a223087176b88c7fd39e5acf0c095ce3edf95a4ed119,sim
2020,1,2020-01-16,não,59583.9,49309.3,44589.850000000006,34296.3,14994.05,15013.0,3850.0,3000.0,1625.0,1200.0,https://sbicafe.ufv.br/server/api/core/bitstreams/2157715b-b628-482f-a1e4-faeaf77b71d1/content,total-BRASIL:20;arabica-BRASIL:22;conilon-BRASIL:24;total-BA:20;arabica-BA:22,f3b605399fa89ea00a108250b7e5edb67565d05cba457373dfea7416797227ae,sim
2020,3,2020-09-22,não,61628.4,49309.3,47375.7,34296.3,14252.7,15013.0,4138.2,3000.0,2018.2,1200.0,https://sbicafe.ufv.br/server/api/core/bitstreams/356e19c4-998d-4f31-ba3d-f2e37e035306/content,total-BRASIL:20;arabica-BRASIL:22;conilon-BRASIL:24;total-BA:20;arabica-BA:22,7ce2e5f115ecd0d1f4efc7810cc27c86e92c3ba8ed46a0bf9474bf3ee6c5c4b4,sim
2020,4,2020-12-17,não,63077.9,49309.3,48767.1,34296.3,14310.8,15013.0,3986.7,3000.0,1866.7,1200.0,https://sbicafe.ufv.br/server/api/core/bitstreams/93a5597c-f1a5-423a-baf6-d95b8466473f/content,total-BRASIL:21;arabica-BRASIL:23;conilon-BRASIL:25;total-BA:21;arabica-BA:23,ffcc1c4db18b1d896d57481d5e695aca26838073b68402c6c626e03e94a7b6d2,sim
2021,1,2021-01-21,não,46721.3,63077.9,31354.9,48767.1,15366.4,14310.8,4080.75,3986.7,1797.0,1866.7,https://sbicafe.ufv.br/server/api/core/bitstreams/d117815b-fbcb-474f-aa25-d711d5b94214/content,total-BRASIL:28;arabica-BRASIL:30;conilon-BRASIL:32;total-BA:28;arabica-BA:30,c709ccd68da07af671cce2f3d35296d63ba376f7785cdb49be3604ade6f50343,sim
2021,2,2021-05-25,não,48807.0,63077.9,33364.8,,15442.2,,3955.0,3986.7,,,https://sbicafe.ufv.br/server/api/core/bitstreams/11ccec21-3f36-468f-a5db-2846ed8b2135/content,total-BRASIL:25;arabica-BRASIL:p10;conilon-BRASIL:p10;total-BA:25,d480f3073d4c93314a1ba6686b51f72b07369506f4697c46785d8cf9117dede8,sim
2021,3,2021-09-21,não,48233.66,63077.91241905756,31860.210000000003,48737.20441905757,16373.45,14310.808,3812.9,3986.7,1534.15,1866.7,https://web.archive.org/web/20210923090807id_/https://www.conab.gov.br/component/k2/item/download/39156_04e2afdae37a9fedf486de94632c9129,total-BRASIL:1 Café Total;arabica-BRASIL:2 Café Arábica;conilon-BRASIL:3 Café Conilon;total-BA:1 Café Total;arabica-BA:2 Café Arábica,0f6ab5dafb35e9cbe4a093e7a859544f3066c69e82f69787ba23e46cfd12dd4a,sim
2021,4,2021-12-16,não,48652.31,63077.91241905756,32207.01,48737.20441905757,16445.3,14310.808,3813.4,3986.7,1534.65,1866.7,https://web.archive.org/web/20220624152214id_/https://www.conab.gov.br/component/k2/item/download/40315_20fa95adcebc75625ef8869d26d6ce3e,total-BRASIL:1 Café Total;arabica-BRASIL:2 Café Arábica;conilon-BRASIL:3 Café Conilon;total-BA:1 Café Total;arabica-BA:2 Café Arábica,9192a9fdcec44350b9c81f4bb97771b3fde3204573d02e18791de96ffef35db8,sim
2022,1,2022-01-18,não,55743.1,47716.0,38783.9,31423.5,16959.199999999997,16292.5,3960.0,3469.0,1704.0,1229.0,https://web.archive.org/web/20220624152202id_/https://www.conab.gov.br/component/k2/item/download/40912_318125808ad3c9cee5834e4adb2446b2,total-BRASIL:1 Café Total;arabica-BRASIL:2 Café Arábica;conilon-BRASIL:3 Café Conilon;total-BA:1 Café Total;arabica-BA:2 Café Arábica,1dde175e20a9d7d69c09695e2dbc1a6043a59b3f1d1c9d2f9f4bd0b3260f961e,sim
2022,2,2022-05-19,não,53428.3,47716.0,35711.9,,17716.4,,3649.0,3469.0,,,https://web.archive.org/web/20240414090631id_/https://www.conab.gov.br/info-agro/safras/cafe/boletim-da-safra-de-cafe/item/download/45173_2fa808fbc01be42bbaf9ad0aad4cc00d,"total-BRASIL:27;arabica-BRASIL:p10,p28;conilon-BRASIL:p10,p29;total-BA:27",321ec3df4ec1c0b0fd8e45fb65039afa0a90c25199cdcea1253d750fb6586920,sim
2022,3,2022-09-20,não,50380.5,47729.8,32410.2,31437.3,17970.3,16292.5,3565.0,3469.0,1232.0,1229.0,https://web.archive.org/web/20221002031456id_/https://www.conab.gov.br/component/k2/item/download/44310_265a13c31f2d1a2d604c2a6c1a542b6f,total-BRASIL:28;arabica-BRASIL:30;conilon-BRASIL:32;total-BA:28;arabica-BA:30,9f4e716d9aa40d7bb1b67d0fd1c35d7e966b10d1348a040e72cbdf0f5a7fa282,sim
2022,4,2022-12-15,não,50920.1,47729.8,32720.8,31437.3,18199.3,16292.5,3604.0,3469.0,1270.5,1229.0,https://web.archive.org/web/20230622045548id_/https://www.conab.gov.br/component/k2/item/download/45502_94f81af36eb923bc7561183a3f1e1761,total-BRASIL:24;arabica-BRASIL:26;conilon-BRASIL:27;total-BA:24;arabica-BA:26,618da57dfd0cf27fe365f978421e012547148aaac053f09e638a57e845bb9182,sim
2023,1,2023-01-19,não,54944.0,50920.1,37435.1,32720.8,17508.9,18199.3,3624.0,3603.5,1231.0,1270.5,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/1o-levantamento-de-cafe-safra-2023/boletim-cafe-janeiro-2023,total-BRASIL:13;arabica-BRASIL:27;conilon-BRASIL:34;total-BA:13;arabica-BA:27,3e40c74264e7aaafc7472f9f3624d618dd44b5c5ae34814518b53949f47aa0cc,sim
2023,2,2023-05-18,não,54742.9,50920.1,37929.2,32720.8,16813.7,18199.3,3643.0,3603.5,1168.0,1270.5,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/2o-levantamento-de-cafe-safra-2023/boletim-cafe-maio-2023,total-BRASIL:13;arabica-BRASIL:29;conilon-BRASIL:36;total-BA:13;arabica-BA:29,58b7c736ea19cfd46987da6b9e44a32fab8cbae832a367844c49e1dce118a532,sim
2023,3,2023-09-20,não,54360.6,50920.1,38161.8,32720.8,16198.8,18199.3,3418.5,3603.5,1129.4,1270.5,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/3o-levantamento-de-cafe-safra-2023/boletim-cafe-setembro-2023,total-BRASIL:13;arabica-BRASIL:31;conilon-BRASIL:37;total-BA:13;arabica-BA:31,86e5650672267c29b987a62d574a4ae2a778477a40ade1013674be882c975710,sim
2023,4,2023-12-14,não,55072.3,50920.1,38904.9,32720.8,16167.4,18199.3,3396.7,3603.5,1107.6,1270.5,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/4o-levantamento-de-cafe-safra-2023/boletim-cafe-dezembro-2023,total-BRASIL:13;arabica-BRASIL:32;conilon-BRASIL:41;total-BA:13;arabica-BA:32,be0041f738534b32f9777cf3ce9c422a71e06a8063ccaa1908b15b0f00de5ede,sim
2024,1,2024-01-18,não,58082.2,55072.3,40749.2,38904.9,17333.0,16167.4,3614.8,3396.7,1224.8,1107.6,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/1o-levantamento-de-cafe-safra-2024/boletim-cafe-janeiro-2024,total-BRASIL:14;arabica-BRASIL:29;conilon-BRASIL:39;total-BA:14;arabica-BA:29,eb70ae314ea94045b2154e3ce173f2a15192ff10581e4aaf428ed28162c50f42,sim
2024,2,2024-05-23,não,58813.8,55072.3,42106.7,38904.9,16707.1,16167.4,3564.6,3396.7,1082.7,1107.6,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/2o-levantamento-de-cafe-safra-2024/boletim-cafe-maio-2024,total-BRASIL:15;arabica-BRASIL:36;conilon-BRASIL:48;total-BA:15;arabica-BA:36,cceba886f88ff46d011c80d5d9c677abef7b8ce29c711206ab63bc50d2026f11,sim
2024,3,2024-09-19,não,54789.4,55072.3,39585.2,38904.9,15204.2,16167.4,3097.9,3396.7,1113.2,1107.6,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/3o-levantamento-de-cafe-safra-2024/boletim-cafe-setembro-2024,total-BRASIL:13;arabica-BRASIL:40;conilon-BRASIL:51;total-BA:13;arabica-BA:39,b2019ee3a6246b5f1c76674c81b5e78f6a393569bdc2e932588514baca25dd32,sim
2024,4,2025-01-21,não,54215.1,55072.3,39598.4,38904.9,14616.7,16167.4,3067.4,3396.7,1116.8,1107.6,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/4o-levantamento-de-cafe-safra-2024/boletim-cafe-janeiro-2025,total-BRASIL:13;arabica-BRASIL:36;conilon-BRASIL:47;total-BA:13;arabica-BA:36,20599caa38c3f2f6ff5570e35374de6294f5f9dd8a58a887c71776ece019a42d,sim
2025,1,2025-01-28,não,51814.4,54215.1,34684.4,39598.4,17130.0,14616.7,3412.9,3067.4,1162.7,1116.8,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/1o-levantamento-de-cafe-safra-2025/boletim-cafe-janeiro-2025,total-BRASIL:13;arabica-BRASIL:30;conilon-BRASIL:40;total-BA:13;arabica-BA:30,a5fe43dc63204eac0fbfb29256902ad7a3b877ac1f95f7047e48f23f8d05fc7c,sim
2025,2,2025-05-06,não,55674.9,54215.1,36976.9,39598.4,18698.0,14616.7,3679.5,3067.4,1179.5,1116.8,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/2o-levantamento-de-cafe-safra-2025/boletim-cafe-maio-2025,total-BRASIL:13;arabica-BRASIL:36;conilon-BRASIL:48;total-BA:13;arabica-BA:36,f3660885f6a9fcb60a45e0789668d37165d56920541e18f0f24b6ae99be155e7,sim
2025,3,2025-09-04,não,55203.9,54215.1,35150.2,39598.4,20053.7,14616.7,4093.9,3067.4,1143.9,1116.8,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/3o-levantamento-de-cafe-safra-2025/boletim-cafe-setembro-2025,total-BRASIL:13;arabica-BRASIL:39;conilon-BRASIL:51;total-BA:13;arabica-BA:39,fef48bbdf29f73bad1e53ab8f44ba895a4aff4055d2c8615c8baaa3947ba9845,sim
2025,4,2025-12-04,não,56535.3,54215.1,35763.1,39598.4,20772.2,14616.7,4434.5,3067.4,1144.5,1116.8,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/4o-levantamento-de-cafe-safra-2025/boletim-cafe-dezembro-2025,total-BRASIL:14;arabica-BRASIL:38;conilon-BRASIL:50;total-BA:14;arabica-BA:37,fd0c94d2f7df8e5685ca1757294563276b4db6fcbcb1a2a60759e83c2a1f0eaa,sim
2026,1,2026-02-05,não,66186.3,56535.3,44091.0,35763.1,22095.3,20772.2,4610.6,4434.5,1181.3,1144.5,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/1o-levantamento-de-cafe-safra-2026/boletim-de-safras-cafe-fevereiro-26.pdf,total-BRASIL:13;arabica-BRASIL:38;conilon-BRASIL:53;total-BA:13;arabica-BA:38,c01473e1a71e78a1eb71b151644f9fc3bdf814cbda988aeb089aac6fde71d679,sim
2026,2,2026-05-21,não,66701.1,56535.3,45772.8,35763.1,20928.3,20772.2,4698.2,4434.5,1198.2,1144.5,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/2o-levantamento-de-cafe-safra-2026/boletim-de-safras-cafe-mai_26.pdf,total-BRASIL:13;arabica-BRASIL:38;conilon-BRASIL:51;total-BA:13;arabica-BA:38,9d9fabadca6916ff10fc5f84e18a5e9dd2152a69234b302922a0a019cb6e956d,sim
2026,3,2026-09-24,não,67606.0,56535.3,48213.0,35763.1,19393.0,20772.2,4488.2,4434.5,1188.2,1144.5,https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/safras/safra-de-cafe/3o-levantamento-de-cafe-safra-2026/boletim-de-safras-cafe-set_26.pdf,total-BRASIL:13;arabica-BRASIL:41;conilon-BRASIL:56;total-BA:13;arabica-BA:41,03bd1828fbd0cd8e66b4ddc66b1404ccf77877f82483242012aab829b8427a62,sim
```

### `relatorio/tabelas/conab_validacao.csv`

```text
regra,safra,levantamento,valor,limite,resultado
chave_unica,2015,1,0.0,0.0,ok
chave_unica,2015,2,0.0,0.0,ok
chave_unica,2015,4,0.0,0.0,ok
chave_unica,2016,1,0.0,0.0,ok
chave_unica,2016,2,0.0,0.0,ok
chave_unica,2016,3,0.0,0.0,ok
chave_unica,2016,4,0.0,0.0,ok
chave_unica,2017,1,0.0,0.0,ok
chave_unica,2017,2,0.0,0.0,ok
chave_unica,2017,3,0.0,0.0,ok
chave_unica,2017,4,0.0,0.0,ok
chave_unica,2018,1,0.0,0.0,ok
chave_unica,2018,2,0.0,0.0,ok
chave_unica,2018,3,0.0,0.0,ok
chave_unica,2018,4,0.0,0.0,ok
chave_unica,2019,1,0.0,0.0,ok
chave_unica,2019,2,0.0,0.0,ok
chave_unica,2019,3,0.0,0.0,ok
chave_unica,2019,4,0.0,0.0,ok
chave_unica,2020,1,0.0,0.0,ok
chave_unica,2020,3,0.0,0.0,ok
chave_unica,2020,4,0.0,0.0,ok
chave_unica,2021,1,0.0,0.0,ok
chave_unica,2021,2,0.0,0.0,ok
chave_unica,2021,3,0.0,0.0,ok
chave_unica,2021,4,0.0,0.0,ok
chave_unica,2022,1,0.0,0.0,ok
chave_unica,2022,2,0.0,0.0,ok
chave_unica,2022,3,0.0,0.0,ok
chave_unica,2022,4,0.0,0.0,ok
chave_unica,2023,1,0.0,0.0,ok
chave_unica,2023,2,0.0,0.0,ok
chave_unica,2023,3,0.0,0.0,ok
chave_unica,2023,4,0.0,0.0,ok
chave_unica,2024,1,0.0,0.0,ok
chave_unica,2024,2,0.0,0.0,ok
chave_unica,2024,3,0.0,0.0,ok
chave_unica,2024,4,0.0,0.0,ok
chave_unica,2025,1,0.0,0.0,ok
chave_unica,2025,2,0.0,0.0,ok
chave_unica,2025,3,0.0,0.0,ok
chave_unica,2025,4,0.0,0.0,ok
chave_unica,2026,1,0.0,0.0,ok
chave_unica,2026,2,0.0,0.0,ok
chave_unica,2026,3,0.0,0.0,ok
soma_arabica_conilon,2015,1,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2015,2,0.0,1.0,ok
soma_arabica_conilon,2015,4,0.0,1.0,ok
soma_arabica_conilon,2016,1,0.0,1.0,ok
soma_arabica_conilon,2016,2,0.0,1.0,ok
soma_arabica_conilon,2016,3,0.0,1.0,ok
soma_arabica_conilon,2016,4,0.0,1.0,ok
soma_arabica_conilon,2017,1,0.0,1.0,ok
soma_arabica_conilon,2017,2,0.0,1.0,ok
soma_arabica_conilon,2017,3,0.0,1.0,ok
soma_arabica_conilon,2017,4,0.0,1.0,ok
soma_arabica_conilon,2018,1,0.0,1.0,ok
soma_arabica_conilon,2018,2,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2018,3,0.0,1.0,ok
soma_arabica_conilon,2018,4,0.0,1.0,ok
soma_arabica_conilon,2019,1,0.0,1.0,ok
soma_arabica_conilon,2019,2,0.0,1.0,ok
soma_arabica_conilon,2019,3,0.0,1.0,ok
soma_arabica_conilon,2019,4,0.0,1.0,ok
soma_arabica_conilon,2020,1,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2020,3,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2020,4,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2021,1,0.0,1.0,ok
soma_arabica_conilon,2021,2,0.0,1.0,ok
soma_arabica_conilon,2021,3,0.0,1.0,ok
soma_arabica_conilon,2021,4,0.0,1.0,ok
soma_arabica_conilon,2022,1,0.0,1.0,ok
soma_arabica_conilon,2022,2,0.0,1.0,ok
soma_arabica_conilon,2022,3,0.0,1.0,ok
soma_arabica_conilon,2022,4,0.0,1.0,ok
soma_arabica_conilon,2023,1,0.0,1.0,ok
soma_arabica_conilon,2023,2,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2023,3,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2023,4,0.0,1.0,ok
soma_arabica_conilon,2024,1,0.0,1.0,ok
soma_arabica_conilon,2024,2,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2024,3,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2024,4,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2025,1,0.0,1.0,ok
soma_arabica_conilon,2025,2,0.0,1.0,ok
soma_arabica_conilon,2025,3,7.275957614183426e-12,1.0,ok
soma_arabica_conilon,2025,4,0.0,1.0,ok
soma_arabica_conilon,2026,1,0.0,1.0,ok
soma_arabica_conilon,2026,2,0.0,1.0,ok
soma_arabica_conilon,2026,3,0.0,1.0,ok
datas_em_ordem,2015,1,0.0,0.0,ok
datas_em_ordem,2015,2,147.0,0.0,ok
datas_em_ordem,2015,4,191.0,0.0,ok
datas_em_ordem,2016,1,34.0,0.0,ok
datas_em_ordem,2016,2,125.0,0.0,ok
datas_em_ordem,2016,3,120.0,0.0,ok
datas_em_ordem,2016,4,92.0,0.0,ok
datas_em_ordem,2017,1,26.0,0.0,ok
datas_em_ordem,2017,2,121.0,0.0,ok
datas_em_ordem,2017,3,126.0,0.0,ok
datas_em_ordem,2017,4,91.0,0.0,ok
datas_em_ordem,2018,1,28.0,0.0,ok
datas_em_ordem,2018,2,119.0,0.0,ok
datas_em_ordem,2018,3,124.0,0.0,ok
datas_em_ordem,2018,4,91.0,0.0,ok
datas_em_ordem,2019,1,30.0,0.0,ok
datas_em_ordem,2019,2,119.0,0.0,ok
datas_em_ordem,2019,3,124.0,0.0,ok
datas_em_ordem,2019,4,91.0,0.0,ok
datas_em_ordem,2020,1,30.0,0.0,ok
datas_em_ordem,2020,3,250.0,0.0,ok
datas_em_ordem,2020,4,86.0,0.0,ok
datas_em_ordem,2021,1,35.0,0.0,ok
datas_em_ordem,2021,2,124.0,0.0,ok
datas_em_ordem,2021,3,119.0,0.0,ok
datas_em_ordem,2021,4,86.0,0.0,ok
datas_em_ordem,2022,1,33.0,0.0,ok
datas_em_ordem,2022,2,121.0,0.0,ok
datas_em_ordem,2022,3,124.0,0.0,ok
datas_em_ordem,2022,4,86.0,0.0,ok
datas_em_ordem,2023,1,35.0,0.0,ok
datas_em_ordem,2023,2,119.0,0.0,ok
datas_em_ordem,2023,3,125.0,0.0,ok
datas_em_ordem,2023,4,85.0,0.0,ok
datas_em_ordem,2024,1,35.0,0.0,ok
datas_em_ordem,2024,2,126.0,0.0,ok
datas_em_ordem,2024,3,119.0,0.0,ok
datas_em_ordem,2024,4,124.0,0.0,ok
datas_em_ordem,2025,1,7.0,0.0,ok
datas_em_ordem,2025,2,98.0,0.0,ok
datas_em_ordem,2025,3,121.0,0.0,ok
datas_em_ordem,2025,4,91.0,0.0,ok
datas_em_ordem,2026,1,63.0,0.0,ok
datas_em_ordem,2026,2,105.0,0.0,ok
datas_em_ordem,2026,3,126.0,0.0,ok
revisao_anterior,2016,1,0.0,,relato
revisao_anterior_arabica,2016,1,0.0,,relato
revisao_anterior,2016,2,0.0,,relato
revisao_anterior_arabica,2016,2,0.0,,relato
revisao_anterior,2016,3,0.0,,relato
revisao_anterior_arabica,2016,3,0.0,,relato
revisao_anterior,2016,4,0.19999999999708962,,relato
revisao_anterior_arabica,2016,4,0.2000000000007276,,relato
revisao_anterior,2017,1,0.0,,relato
revisao_anterior_arabica,2017,1,0.0,,relato
revisao_anterior,2017,2,0.0,,relato
revisao_anterior_arabica,2017,2,0.0,,relato
revisao_anterior,2017,3,0.0,,relato
revisao_anterior_arabica,2017,3,0.0,,relato
revisao_anterior,2017,4,0.0,,relato
revisao_anterior_arabica,2017,4,0.0,,relato
revisao_anterior,2018,1,0.0,,relato
revisao_anterior_arabica,2018,1,0.0,,relato
revisao_anterior,2018,2,0.0,,relato
revisao_anterior_arabica,2018,2,0.0,,relato
revisao_anterior,2018,3,0.0,,relato
revisao_anterior_arabica,2018,3,0.0,,relato
revisao_anterior,2018,4,0.0,,relato
revisao_anterior_arabica,2018,4,0.0,,relato
revisao_anterior,2019,1,-0.3000000000029104,,relato
revisao_anterior_arabica,2019,1,0.0,,relato
revisao_anterior,2019,2,-0.3000000000029104,,relato
revisao_anterior_arabica,2019,2,0.0,,relato
revisao_anterior,2019,3,-0.3000000000029104,,relato
revisao_anterior_arabica,2019,3,0.0,,relato
revisao_anterior,2019,4,-0.3000000000029104,,relato
revisao_anterior_arabica,2019,4,0.0,,relato
revisao_anterior,2020,1,0.0,,relato
revisao_anterior_arabica,2020,1,0.0,,relato
revisao_anterior,2020,3,0.0,,relato
revisao_anterior_arabica,2020,3,0.0,,relato
revisao_anterior,2020,4,0.0,,relato
revisao_anterior_arabica,2020,4,0.0,,relato
revisao_anterior,2021,1,0.0,,relato
revisao_anterior_arabica,2021,1,0.0,,relato
revisao_anterior,2021,2,0.0,,relato
revisao_anterior,2021,3,0.012419057558872737,,relato
revisao_anterior_arabica,2021,3,-29.89558094242966,,relato
revisao_anterior,2021,4,0.012419057558872737,,relato
revisao_anterior_arabica,2021,4,-29.89558094242966,,relato
revisao_anterior,2022,1,-936.3099999999977,,relato
revisao_anterior_arabica,2022,1,-783.5099999999984,,relato
revisao_anterior,2022,2,-936.3099999999977,,relato
revisao_anterior,2022,3,-922.5099999999948,,relato
revisao_anterior_arabica,2022,3,-769.7099999999991,,relato
revisao_anterior,2022,4,-922.5099999999948,,relato
revisao_anterior_arabica,2022,4,-769.7099999999991,,relato
revisao_anterior,2023,1,0.0,,relato
revisao_anterior_arabica,2023,1,0.0,,relato
revisao_anterior,2023,2,0.0,,relato
revisao_anterior_arabica,2023,2,0.0,,relato
revisao_anterior,2023,3,0.0,,relato
revisao_anterior_arabica,2023,3,0.0,,relato
revisao_anterior,2023,4,0.0,,relato
revisao_anterior_arabica,2023,4,0.0,,relato
revisao_anterior,2024,1,0.0,,relato
revisao_anterior_arabica,2024,1,0.0,,relato
revisao_anterior,2024,2,0.0,,relato
revisao_anterior_arabica,2024,2,0.0,,relato
revisao_anterior,2024,3,0.0,,relato
revisao_anterior_arabica,2024,3,0.0,,relato
revisao_anterior,2024,4,0.0,,relato
revisao_anterior_arabica,2024,4,0.0,,relato
revisao_anterior,2025,1,0.0,,relato
revisao_anterior_arabica,2025,1,0.0,,relato
revisao_anterior,2025,2,0.0,,relato
revisao_anterior_arabica,2025,2,0.0,,relato
revisao_anterior,2025,3,0.0,,relato
revisao_anterior_arabica,2025,3,0.0,,relato
revisao_anterior,2025,4,0.0,,relato
revisao_anterior_arabica,2025,4,0.0,,relato
revisao_anterior,2026,1,0.0,,relato
revisao_anterior_arabica,2026,1,0.0,,relato
revisao_anterior,2026,2,0.0,,relato
revisao_anterior_arabica,2026,2,0.0,,relato
revisao_anterior,2026,3,0.0,,relato
revisao_anterior_arabica,2026,3,0.0,,relato
levantamento_faltante,2015,3,,,relato
levantamento_faltante,2020,2,,,relato
conferido,2015,1,1.0,1.0,ok
conferido,2015,2,1.0,1.0,ok
conferido,2015,4,1.0,1.0,ok
conferido,2016,1,1.0,1.0,ok
conferido,2016,2,1.0,1.0,ok
conferido,2016,3,1.0,1.0,ok
conferido,2016,4,1.0,1.0,ok
conferido,2017,1,1.0,1.0,ok
conferido,2017,2,1.0,1.0,ok
conferido,2017,3,1.0,1.0,ok
conferido,2017,4,1.0,1.0,ok
conferido,2018,1,1.0,1.0,ok
conferido,2018,2,1.0,1.0,ok
conferido,2018,3,1.0,1.0,ok
conferido,2018,4,1.0,1.0,ok
conferido,2019,1,1.0,1.0,ok
conferido,2019,2,1.0,1.0,ok
conferido,2019,3,1.0,1.0,ok
conferido,2019,4,1.0,1.0,ok
conferido,2020,1,1.0,1.0,ok
conferido,2020,3,1.0,1.0,ok
conferido,2020,4,1.0,1.0,ok
conferido,2021,1,1.0,1.0,ok
conferido,2021,2,1.0,1.0,ok
conferido,2021,3,1.0,1.0,ok
conferido,2021,4,1.0,1.0,ok
conferido,2022,1,1.0,1.0,ok
conferido,2022,2,1.0,1.0,ok
conferido,2022,3,1.0,1.0,ok
conferido,2022,4,1.0,1.0,ok
conferido,2023,1,1.0,1.0,ok
conferido,2023,2,1.0,1.0,ok
conferido,2023,3,1.0,1.0,ok
conferido,2023,4,1.0,1.0,ok
conferido,2024,1,1.0,1.0,ok
conferido,2024,2,1.0,1.0,ok
conferido,2024,3,1.0,1.0,ok
conferido,2024,4,1.0,1.0,ok
conferido,2025,1,1.0,1.0,ok
conferido,2025,2,1.0,1.0,ok
conferido,2025,3,1.0,1.0,ok
conferido,2025,4,1.0,1.0,ok
conferido,2026,1,1.0,1.0,ok
conferido,2026,2,1.0,1.0,ok
conferido,2026,3,1.0,1.0,ok
cobertura,2026,3,45.0,,relato
```

## Anexo B. Saídas completas dos scripts 17 a 22

### `docs/saidas-faseD/saida_17_offline.txt`

```text
boletins.csv: 46 levantamentos, de 2015/1 a 2026/3.

PDFs (--offline: nada é baixado):
  2015/1: ja_existia
  2015/2: ja_existia
  2015/3: faltante (ausente em dados/brutos/conab/pdf/)
  2015/4: ja_existia
  2016/1: ja_existia
  2016/2: ja_existia
  2016/3: ja_existia
  2016/4: ja_existia
  2017/1: ja_existia
  2017/2: ja_existia
  2017/3: ja_existia
  2017/4: ja_existia
  2018/1: ja_existia
  2018/2: ja_existia
  2018/3: ja_existia
  2018/4: ja_existia
  2019/1: ja_existia
  2019/2: ja_existia
  2019/3: ja_existia
  2019/4: ja_existia
  2020/1: ja_existia
  2020/3: ja_existia
  2020/4: ja_existia
  2021/1: ja_existia
  2021/2: ja_existia
  2021/3: faltante (ausente em dados/brutos/conab/pdf/)
  2021/4: faltante (ausente em dados/brutos/conab/pdf/)
  2022/1: faltante (ausente em dados/brutos/conab/pdf/)
  2022/2: ja_existia
  2022/3: ja_existia
  2022/4: ja_existia
  2023/1: ja_existia
  2023/2: ja_existia
  2023/3: ja_existia
  2023/4: ja_existia
  2024/1: ja_existia
  2024/2: ja_existia
  2024/3: ja_existia
  2024/4: ja_existia
  2025/1: ja_existia
  2025/2: ja_existia
  2025/3: ja_existia
  2025/4: ja_existia
  2026/1: ja_existia
  2026/2: ja_existia
  2026/3: ja_existia

Tabelas .xls (fonte alternativa) (--offline: nada é baixado):
  2021/3: ja_existia
  2021/4: ja_existia
  2022/1: ja_existia

PDFs: 42 de 46 disponíveis; 4 faltantes.
  FALTANTE 2015/3 -> salvar como pdf/conab_safra2015_lev3.pdf: ausente em dados/brutos/conab/pdf/
  FALTANTE 2021/3 -> salvar como pdf/conab_safra2021_lev3.pdf: ausente em dados/brutos/conab/pdf/  [fonte alternativa: .xls baixado e conferido]
  FALTANTE 2021/4 -> salvar como pdf/conab_safra2021_lev4.pdf: ausente em dados/brutos/conab/pdf/  [fonte alternativa: .xls baixado e conferido]
  FALTANTE 2022/1 -> salvar como pdf/conab_safra2022_lev1.pdf: ausente em dados/brutos/conab/pdf/  [fonte alternativa: .xls baixado e conferido]
Sem nenhuma fonte (nem PDF nem .xls): 1.

Validação gravada em relatorio/tabelas/conab_validacao.csv (265 linhas).
regra                     resultado
chave_unica               ok           45
cobertura                 relato        1
conferido                 ok           45
datas_em_ordem            ok           45
levantamento_faltante     relato        2
revisao_anterior          relato       42
revisao_anterior_arabica  relato       40
soma_arabica_conilon      ok           45
  relato: revisao_anterior 2016/1 valor=0.0
  relato: revisao_anterior_arabica 2016/1 valor=0.0
  relato: revisao_anterior 2016/2 valor=0.0
  relato: revisao_anterior_arabica 2016/2 valor=0.0
  relato: revisao_anterior 2016/3 valor=0.0
  relato: revisao_anterior_arabica 2016/3 valor=0.0
  relato: revisao_anterior 2016/4 valor=0.19999999999708962
  relato: revisao_anterior_arabica 2016/4 valor=0.2000000000007276
  relato: revisao_anterior 2017/1 valor=0.0
  relato: revisao_anterior_arabica 2017/1 valor=0.0
  relato: revisao_anterior 2017/2 valor=0.0
  relato: revisao_anterior_arabica 2017/2 valor=0.0
  relato: revisao_anterior 2017/3 valor=0.0
  relato: revisao_anterior_arabica 2017/3 valor=0.0
  relato: revisao_anterior 2017/4 valor=0.0
  relato: revisao_anterior_arabica 2017/4 valor=0.0
  relato: revisao_anterior 2018/1 valor=0.0
  relato: revisao_anterior_arabica 2018/1 valor=0.0
  relato: revisao_anterior 2018/2 valor=0.0
  relato: revisao_anterior_arabica 2018/2 valor=0.0
  relato: revisao_anterior 2018/3 valor=0.0
  relato: revisao_anterior_arabica 2018/3 valor=0.0
  relato: revisao_anterior 2018/4 valor=0.0
  relato: revisao_anterior_arabica 2018/4 valor=0.0
  relato: revisao_anterior 2019/1 valor=-0.3000000000029104
  relato: revisao_anterior_arabica 2019/1 valor=0.0
  relato: revisao_anterior 2019/2 valor=-0.3000000000029104
  relato: revisao_anterior_arabica 2019/2 valor=0.0
  relato: revisao_anterior 2019/3 valor=-0.3000000000029104
  relato: revisao_anterior_arabica 2019/3 valor=0.0
  relato: revisao_anterior 2019/4 valor=-0.3000000000029104
  relato: revisao_anterior_arabica 2019/4 valor=0.0
  relato: revisao_anterior 2020/1 valor=0.0
  relato: revisao_anterior_arabica 2020/1 valor=0.0
  relato: revisao_anterior 2020/3 valor=0.0
  relato: revisao_anterior_arabica 2020/3 valor=0.0
  relato: revisao_anterior 2020/4 valor=0.0
  relato: revisao_anterior_arabica 2020/4 valor=0.0
  relato: revisao_anterior 2021/1 valor=0.0
  relato: revisao_anterior_arabica 2021/1 valor=0.0
  relato: revisao_anterior 2021/2 valor=0.0
  relato: revisao_anterior 2021/3 valor=0.012419057558872737
  relato: revisao_anterior_arabica 2021/3 valor=-29.89558094242966
  relato: revisao_anterior 2021/4 valor=0.012419057558872737
  relato: revisao_anterior_arabica 2021/4 valor=-29.89558094242966
  relato: revisao_anterior 2022/1 valor=-936.3099999999977
  relato: revisao_anterior_arabica 2022/1 valor=-783.5099999999984
  relato: revisao_anterior 2022/2 valor=-936.3099999999977
  relato: revisao_anterior 2022/3 valor=-922.5099999999948
  relato: revisao_anterior_arabica 2022/3 valor=-769.7099999999991
  relato: revisao_anterior 2022/4 valor=-922.5099999999948
  relato: revisao_anterior_arabica 2022/4 valor=-769.7099999999991
  relato: revisao_anterior 2023/1 valor=0.0
  relato: revisao_anterior_arabica 2023/1 valor=0.0
  relato: revisao_anterior 2023/2 valor=0.0
  relato: revisao_anterior_arabica 2023/2 valor=0.0
  relato: revisao_anterior 2023/3 valor=0.0
  relato: revisao_anterior_arabica 2023/3 valor=0.0
  relato: revisao_anterior 2023/4 valor=0.0
  relato: revisao_anterior_arabica 2023/4 valor=0.0
  relato: revisao_anterior 2024/1 valor=0.0
  relato: revisao_anterior_arabica 2024/1 valor=0.0
  relato: revisao_anterior 2024/2 valor=0.0
  relato: revisao_anterior_arabica 2024/2 valor=0.0
  relato: revisao_anterior 2024/3 valor=0.0
  relato: revisao_anterior_arabica 2024/3 valor=0.0
  relato: revisao_anterior 2024/4 valor=0.0
  relato: revisao_anterior_arabica 2024/4 valor=0.0
  relato: revisao_anterior 2025/1 valor=0.0
  relato: revisao_anterior_arabica 2025/1 valor=0.0
  relato: revisao_anterior 2025/2 valor=0.0
  relato: revisao_anterior_arabica 2025/2 valor=0.0
  relato: revisao_anterior 2025/3 valor=0.0
  relato: revisao_anterior_arabica 2025/3 valor=0.0
  relato: revisao_anterior 2025/4 valor=0.0
  relato: revisao_anterior_arabica 2025/4 valor=0.0
  relato: revisao_anterior 2026/1 valor=0.0
  relato: revisao_anterior_arabica 2026/1 valor=0.0
  relato: revisao_anterior 2026/2 valor=0.0
  relato: revisao_anterior_arabica 2026/2 valor=0.0
  relato: revisao_anterior 2026/3 valor=0.0
  relato: revisao_anterior_arabica 2026/3 valor=0.0
  relato: levantamento_faltante 2015/3 valor=nan
  relato: levantamento_faltante 2020/2 valor=nan
```

### `docs/saidas-faseD/saida_18_offline.txt`

```text
NASA POWER (--offline): lido clima_pontos_bahia.csv, nada foi baixado.

NASA POWER por ponto (chuva_mm_dia):
  DOM_BASILIO  142 meses, de 2015-01 a 2026-10; último mês com chuva 2026-10; ausentes: chuva 0, temp_min 0, temp_max 0
  PIATA        142 meses, de 2015-01 a 2026-10; último mês com chuva 2026-10; ausentes: chuva 0, temp_min 0, temp_max 0
  BRUMADO      142 meses, de 2015-01 a 2026-10; último mês com chuva 2026-10; ausentes: chuva 0, temp_min 0, temp_max 0

Pares de pontos na mesma célula da grade (séries idênticas)?
  DOM_BASILIO e PIATA: diferentes (diferença máxima da chuva 4.750 mm/dia)
  DOM_BASILIO e BRUMADO: IDÊNTICAS (mesma célula)
  PIATA e BRUMADO: diferentes (diferença máxima da chuva 4.750 mm/dia)

INMET: (--offline: sem rede)

Gravados: inmet_mensal.csv (414 linhas) e inmet_completude.csv (39 linhas)

COMPLETUDE do INMET (meses válidos: pelo menos 80% das horas com registro de chuva):
  A425 2015-2022: 84 de 96 meses válidos (87.5%)
  A430 2015-2022: 89 de 96 meses válidos (92.7%)
  A433 2015-2022: 90 de 96 meses válidos (93.8%)
  Por ano (meses válidos/totais):
   A425: 2015 12/12, 2016 11/12, 2017 10/12, 2018 12/12, 2019 12/12, 2020 12/12, 2021 3/12, 2022 12/12, 2023 6/12, 2024 11/12, 2025 0/12, 2026 0/6
   A430: 2015 12/12, 2016 10/12, 2017 9/12, 2018 12/12, 2019 12/12, 2020 12/12, 2021 10/12, 2022 12/12, 2023 12/12, 2024 10/12, 2025 0/12, 2026 0/6
   A433: 2015 12/12, 2016 8/12, 2017 12/12, 2018 12/12, 2019 12/12, 2020 12/12, 2021 10/12, 2022 12/12, 2023 12/12, 2024 12/12, 2025 10/12, 2026 0/6

VALIDAÇÃO do NASA POWER contra o INMET (só meses válidos nas duas fontes; viés = POWER − INMET):
  A433 x BRUMADO: 124 meses em comum; correlação da chuva 0.877; correlação das anomalias 0.841; viés +0.256 mm/dia
  A430 x PIATA: 111 meses em comum; correlação da chuva 0.720; correlação das anomalias 0.657; viés +0.201 mm/dia

Meses depois de 2026-06 nunca alimentam o modelo. O INMET serve só para validação e contexto; o A4 e o A5 usam o NASA POWER.
```

### `docs/saidas-faseD/saida_19.txt`

```text
Linhas: 129 (2016-01 a 2026-09); as 53 colunas antigas são idênticas às de dataset_mensal.csv.
SC-D04: para todo mês, conab_data_divulgacao_ref <= último dia do mês.
As 4 colunas auxiliares da Conab não estão em nenhuma lista de variáveis.

Ausentes nas colunas novas (nada é preenchido):
  conab_var_prod_total             0
  conab_bienal_arabica             0
  chuva_anom_ba_l3                 0
  chuva_anom_ba_l6                 0
  conab_safra_ref                  0
  conab_lev_ref                    0
  conab_data_divulgacao_ref        0
  conab_meses_desde_divulgacao     0

Gravado: dataset_mensal_faseD.csv (129 linhas, 61 colunas).
Coluna a coluna (resumo):
                      count    mean      min      max
conab_var_prod_total  129.0  4.6576 -25.9308  37.1087
conab_bienal_arabica  129.0  0.2403  -1.0000   1.0000
chuva_anom_ba_l3      129.0 -0.1790  -3.9962   8.5425
chuva_anom_ba_l6      129.0 -0.1628  -3.9962   8.5425
```

### `docs/saidas-faseD/saida_20_rodada1.txt`

```text

Validação NASA POWER contra INMET:
estacao   ponto  meses_em_comum primeiro_mes_comum ultimo_mes_comum  corr_chuva  corr_anomalia  vies_mm_dia
   A433 BRUMADO             124            2015-01          2025-10      0.8775         0.8410       0.2558
   A430   PIATA             111            2015-01          2024-10      0.7203         0.6574       0.2013
  tabela validacao_power_inmet.csv (2 linhas)
  figura 22_validacao_power_inmet.png
  figura 23_chuva_bahia_anomalias.png
  tabela conab_producao_por_safra.csv (12 linhas)
  tabela conab_alternancia_arabica.csv (12 linhas)
  trocas de sinal da variação anual do arábica: 8 em 11 variações
  figura 20_conab_producao_bienalidade.png
  figura 21_conab_vs_alvo.png

Correlação de Pearson das variáveis novas com o alvo, só no treino (72 meses):
            variavel bloco  n_treino  corr_alvo_alta  corr_alvo_acum_12m
conab_var_prod_total     C        72         -0.1004             -0.2914
conab_bienal_arabica     C        72          0.1140             -0.1179
    chuva_anom_ba_l3     B        72          0.0525              0.0015
    chuva_anom_ba_l6     B        72          0.0215              0.1085
  tabela correlacao_blocos_alvo_treino.csv (4 linhas)
```

### `docs/saidas-faseD/saida_21.txt`

```text
SHA-256 dos arquivos da Fase B ANTES:
  validacao_cruzada.csv              eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582
  hiperparametros_escolhidos.csv     4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88
  modelos_treinados.joblib           36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44
  politica_alertas_teste.csv        6786049bef541cc5ee9e93d6d4cd44d445798a803076178c9d3cc38618f1b2b9

Treino 72 e teste 33 linhas, as mesmas da Fase B; variantes: R 15 variáveis, R+C 17 variáveis, R+B 17 variáveis, R+C+B 19 variáveis
Validação cruzada temporal: TimeSeriesSplit(n_splits=3, test_size=12, gap=12)
  Divisão 1: treino 24 linhas (2016-01 a 2017-12), alta 14 e queda 10 | validação 12 linhas (2019-01 a 2019-12), alta 6 e queda 6
  AVISO: o treino da divisão 1 tem só 24 linhas (menos de 30); resultado instável.
  Divisão 2: treino 36 linhas (2016-01 a 2018-12), alta 14 e queda 22 | validação 12 linhas (2020-01 a 2020-12), alta 12 e queda 0
  Divisão 3: treino 48 linhas (2016-01 a 2019-12), alta 20 e queda 28 | validação 12 linhas (2021-01 a 2021-12), alta 12 e queda 0
Verificação prévia OK: com as 13 variáveis, as 21 notas e as escolhas reproduzem validacao_cruzada.csv (diferença máxima permitida 1e-12).

Variante R (15 variáveis): notas de CV
  logistica          {'C': 0.01}                                0.6486 
  logistica          {'C': 0.1}                                 0.7498 <- escolhida
  logistica          {'C': 1}                                   0.7778 
  logistica          {'C': 10}                                  0.7498 
  ridge              {'alpha': 1000}                            32.4424 
  ridge              {'alpha': 100}                             31.2784 <- escolhida
  ridge              {'alpha': 10}                              32.5388 
  ridge              {'alpha': 1}                               34.7574 
  ridge              {'alpha': 0.1}                             35.6588 
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 5}    0.6453 <- escolhida
  rf_classificacao   {'max_depth': 3, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 3, 'min_samples_leaf': 5}    0.6453 
  rf_classificacao   {'max_depth': 4, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 4, 'min_samples_leaf': 5}    0.6453 
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 10}   34.6379 <- escolhida
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 5}    33.8683 
  rf_regressao       {'max_depth': 3, 'min_samples_leaf': 10}   34.6379 
  rf_regressao       {'max_depth': 3, 'min_samples_leaf': 5}    33.8364 
  rf_regressao       {'max_depth': 4, 'min_samples_leaf': 10}   34.6379 
  rf_regressao       {'max_depth': 4, 'min_samples_leaf': 5}    33.8327 
config.FEATURES_MODELO restaurada: 13 variáveis

Variante R+C (17 variáveis): notas de CV
  logistica          {'C': 0.01}                                0.6486 
  logistica          {'C': 0.1}                                 0.7231 
  logistica          {'C': 1}                                   0.7778 <- escolhida
  logistica          {'C': 10}                                  0.7778 
  ridge              {'alpha': 1000}                            32.4803 
  ridge              {'alpha': 100}                             31.4397 <- escolhida
  ridge              {'alpha': 10}                              32.4270 
  ridge              {'alpha': 1}                               34.4244 
  ridge              {'alpha': 0.1}                             35.9570 
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 5}    0.6486 <- escolhida
  rf_classificacao   {'max_depth': 3, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 3, 'min_samples_leaf': 5}    0.6486 
  rf_classificacao   {'max_depth': 4, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 4, 'min_samples_leaf': 5}    0.6486 
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 10}   34.5509 
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 5}    33.2590 <- escolhida
  rf_regressao       {'max_depth': 3, 'min_samples_leaf': 10}   34.5509 
  rf_regressao       {'max_depth': 3, 'min_samples_leaf': 5}    33.1537 
  rf_regressao       {'max_depth': 4, 'min_samples_leaf': 10}   34.5509 
  rf_regressao       {'max_depth': 4, 'min_samples_leaf': 5}    33.1511 
config.FEATURES_MODELO restaurada: 13 variáveis

Variante R+B (17 variáveis): notas de CV
  logistica          {'C': 0.01}                                0.6250 
  logistica          {'C': 0.1}                                 0.7231 
  logistica          {'C': 1}                                   0.7778 <- escolhida
  logistica          {'C': 10}                                  0.7778 
  ridge              {'alpha': 1000}                            32.4420 
  ridge              {'alpha': 100}                             31.2309 <- escolhida
  ridge              {'alpha': 10}                              32.0994 
  ridge              {'alpha': 1}                               34.2726 
  ridge              {'alpha': 0.1}                             35.4228 
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 5}    0.6453 <- escolhida
  rf_classificacao   {'max_depth': 3, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 3, 'min_samples_leaf': 5}    0.6453 
  rf_classificacao   {'max_depth': 4, 'min_samples_leaf': 10}   0.4000 
  rf_classificacao   {'max_depth': 4, 'min_samples_leaf': 5}    0.6453 
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 10}   34.6232 <- escolhida
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 5}    33.8406 
  rf_regressao       {'max_depth': 3, 'min_samples_leaf': 10}   34.6232 
  rf_regressao       {'max_depth': 3, 'min_samples_leaf': 5}    33.8075 
  rf_regressao       {'max_depth': 4, 'min_samples_leaf': 10}   34.6232 
  rf_regressao       {'max_depth': 4, 'min_samples_leaf': 5}    33.8041 
config.FEATURES_MODELO restaurada: 13 variáveis

Variante R+C+B (19 variáveis): notas de CV
  logistica          {'C': 0.01}                                0.6250 
  logistica          {'C': 0.1}                                 0.7231 
  logistica          {'C': 1}                                   0.7778 <- escolhida
  logistica          {'C': 10}                                  0.7498 
  ridge              {'alpha': 1000}                            32.4799 
  ridge              {'alpha': 100}                             31.3930 <- escolhida
  ridge              {'alpha': 10}                              32.0161 
  ridge              {'alpha': 1}                               34.0239 
  ridge              {'alpha': 0.1}                             36.1109 
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 10}   0.3793 
  rf_classificacao   {'max_depth': 2, 'min_samples_leaf': 5}    0.6975 <- escolhida
  rf_classificacao   {'max_depth': 3, 'min_samples_leaf': 10}   0.3793 
  rf_classificacao   {'max_depth': 3, 'min_samples_leaf': 5}    0.6975 
  rf_classificacao   {'max_depth': 4, 'min_samples_leaf': 10}   0.3793 
  rf_classificacao   {'max_depth': 4, 'min_samples_leaf': 5}    0.6975 
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 10}   34.5659 
  rf_regressao       {'max_depth': 2, 'min_samples_leaf': 5}    33.2430 <- escolhida
  rf_regressao       {'max_depth': 3, 'min_samples_leaf': 10}   34.5659 
  rf_regressao       {'max_depth': 3, 'min_samples_leaf': 5}    33.1449 
  rf_regressao       {'max_depth': 4, 'min_samples_leaf': 10}   34.5659 
  rf_regressao       {'max_depth': 4, 'min_samples_leaf': 5}    33.1435 
config.FEATURES_MODELO restaurada: 13 variáveis

R contra os números de partida da Fase C (tolerância 0.0001):
  rf_classificacao nota de CV                  obtido 0.6453  esperado 0.6453  OK
  logistica nota de CV                         obtido 0.7498  esperado 0.7498  OK
  ridge nota de CV                             obtido 31.2784  esperado 31.2784  OK
  rf_regressao nota de CV                      obtido 34.6379  esperado 34.6379  OK
  rf_classificacao macro_f1 no teste           obtido 0.6330  esperado 0.6330  OK
  rf_classificacao acuracia_balanceada no teste obtido 0.6478  esperado 0.6478  OK
  rf_classificacao acuracia no teste           obtido 0.6667  esperado 0.6667  OK
  rf_classificacao f1_alta no teste            obtido 0.7442  esperado 0.7442  OK
  rf_classificacao auc_roc no teste            obtido 0.7391  esperado 0.7391  OK
  ridge rmse no teste                          obtido 32.2740  esperado 32.2740  OK
  rf_regressao rmse no teste                   obtido 27.3014  esperado 27.3014  OK

R contra sensibilidade_robusta.csv (tolerância 1e-06):
  18 valores iguais.

Previsões nos 33 meses do teste idênticas às de modelos_treinados_robusta.joblib (RF e logística, classes e probabilidades).

Decisão dos blocos C (Conab) e B (clima da Bahia), regra da seção 3.3 do pré-registro (docs/preregistro-faseD.md).
Métrica de decisão: nota agrupada de CV (macro-F1) do RF de classificação, na configuração escolhida depois do desempate.
A logística, a regressão e o teste são relatados e não decidem.

Notas (macro-F1 agrupado da CV, RF de classificação):
  R      0.6453
  R+C    0.6486  (diferença para R: +0.0033; supera R em mais de 0.03: não)
  R+B    0.6453  (diferença para R: +0.0000; supera R em mais de 0.03: não)
  R+C+B  0.6975  (diferença para R: +0.0522; supera R em mais de 0.03: sim)

Tolerância: 0.03; diferença exatamente igual à tolerância não conta como superar.
Decisão: R (blocos que entram: nenhum).
Motivo: nenhum bloco superou R em mais de 0.03 (R+C +0.0033, R+B +0.0000); dentro da tolerância fica a versão mais simples.

Leitura: a escolha da variante com robusta (R) é posterior ao teste, e a validação cruzada quase não confirmou o ganho. Ver a seção 3.5: todo resultado é relatado, inclusive "nenhum bloco entrou".

Gravados: comparacao_blocos_faseD.csv, coeficientes_importancias_faseD.csv, erros_producao_faseD.csv, decisao_blocos_faseD.txt e 24_comparacao_blocos_cv.png
AVISO: resultados indicativos: teste com 33 linhas (cerca de 3 janelas independentes); todas as métricas de teste são leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele.

Coeficientes e sinais esperados (H1, H5 e H8, todos negativos):
  R+C    conab_var_prod_total   coef -0.6172 (negativo) importância RF 0.0598  confere: sim
  R+C    conab_bienal_arabica   coef +0.2615 (positivo) importância RF 0.0008  confere: não
  R+B    chuva_anom_ba_l3       coef +0.1868 (positivo) importância RF 0.0091  confere: não
  R+B    chuva_anom_ba_l6       coef +0.1075 (positivo) importância RF 0.0045  confere: não
  R+C+B  conab_var_prod_total   coef -0.6157 (negativo) importância RF 0.0513  confere: sim
  R+C+B  conab_bienal_arabica   coef +0.2451 (positivo) importância RF 0.0059  confere: não
  R+C+B  chuva_anom_ba_l3       coef +0.2044 (positivo) importância RF 0.0048  confere: não
  R+C+B  chuva_anom_ba_l6       coef +0.0526 (positivo) importância RF 0.0050  confere: não

Gravados: modelo_producao.joblib, modelo_producao.json e modelo_producao_resumo_faseD.csv (variante R, 15 variáveis)
Hiperparâmetros: {'rf_classificacao': {'max_depth': 2, 'min_samples_leaf': 5}, 'logistica': {'C': 0.1}}

Produção em R: a política regerada é idêntica ao politica_alertas_teste.csv da US2 (nada gravado).

SHA-256 dos arquivos da Fase B DEPOIS:
  validacao_cruzada.csv              eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582  IGUAL
  hiperparametros_escolhidos.csv     4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88  IGUAL
  modelos_treinados.joblib           36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44  IGUAL
  politica_alertas_teste.csv        6786049bef541cc5ee9e93d6d4cd44d445798a803076178c9d3cc38618f1b2b9  IGUAL
Confirmado: os três arquivos da Fase B e a política da US2 são idênticos antes e depois.
config.FEATURES_MODELO restaurada: 13 variáveis
```

### `docs/saidas-faseD/saida_22_2026-09.txt`

```text
PREVISÃO DE PRODUÇÃO para 2026-09 (janela prevista: 2026-10 a 2027-09); previsão indicativa: modelo com desempenho modesto (teste com 33 linhas, cerca de 3 janelas independentes); não é recomendação de compra, venda ou estocagem.
Modelo de produção: variante R, 15 variáveis.

          modelo                             papel  variaveis classe_prevista  proba_alta
rf_classificacao                  final (produção)         15           queda      0.1564
       logistica             comparação (produção)         15           queda      0.1096
rf_classificacao referência (13 variáveis, Fase B)         13           queda      0.1638

ESTADO DO MÊS: tendência de queda (limiares 0.40 e 0.65).
Alertas: nenhum.

A5 por ponto (janela de 3 meses que termina no último mês com dado, só NASA POWER):
  DOM_BASILIO: meses 2026-07, 2026-08, 2026-09; z = -0.36
  PIATA: meses 2026-07, 2026-08, 2026-09; z = -0.26
Atraso do clima da Bahia: 0 meses; idade do levantamento da Conab: 0 meses.

Monitoramento de drift (|z| > 3 gera alerta), variáveis de produção:
             variavel    valor       z alerta
   cambio_medio_var6m  -1.6611 -0.4953     ok
  cambio_medio_var12m  -4.1491 -0.8360     ok
 arabica_usd_kg_var6m  -1.4925 -0.4432     ok
arabica_usd_kg_var12m -17.7803 -1.1557     ok
        chuva_anom_l3   0.5756  0.5491     ok
        chuva_anom_l6   0.4744  0.4538     ok
      tempmin_anom_l3   0.1934  0.1077     ok
      tempmin_anom_l6  -0.5831 -0.5336     ok
               oni_l6   0.1100 -0.1987     ok
              oni_l12  -0.4300 -0.9780     ok
              mes_sen  -1.0000 -1.4142     ok
              mes_cos  -0.0000 -0.0000     ok
       acum12_passado -17.8015 -1.8376     ok
 robusta_usd_kg_var6m  -5.3846 -0.5552     ok
robusta_usd_kg_var12m -20.8155 -1.0689     ok

Lado a lado em 2026-09: Fase C (RF de 13 variáveis) probabilidade de alta 0.1638 (esperado 0.1638); produção (RF de 15 variáveis) 0.1564.

Gravados em tabelas: previsao_producao_2026-09.csv, alertas_2026-09.csv, monitoramento_drift_producao_2026-09.csv, contexto_conab_2026-09.csv, contexto_chuva_bahia_2026-09.csv
```

## Anexo C. Tabelas novas completas

Valores decimais apresentados com quatro casas; os CSVs originais preservam a precisão integral.

### `relatorio/tabelas/alertas_2026-09.csv`

```text
mes,estado,codigo,texto,valor,muda_estado
```

### `relatorio/tabelas/coeficientes_importancias_faseD.csv`

```text
variante,variavel,hipotese,coef_logistica_padronizado,importancia_rf,sinal_esperado,sinal_obtido,confere,rotulo
R,cambio_medio_var6m,,0.1117,0.0141,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,cambio_medio_var12m,,0.3063,0.0448,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,arabica_usd_kg_var6m,,0.6184,0.2015,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,arabica_usd_kg_var12m,,0.6386,0.2603,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,chuva_anom_l3,,-0.1180,0.0167,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,chuva_anom_l6,,-0.1062,0.0122,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,tempmin_anom_l3,,0.0774,0.0194,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,tempmin_anom_l6,,0.2379,0.0259,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,oni_l6,,0.4080,0.0727,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,oni_l12,,0.5634,0.1200,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,mes_sen,,-0.0744,0.0046,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,mes_cos,,0.0976,0.0029,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,acum12_passado,,0.1068,0.0347,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,robusta_usd_kg_var6m,,0.3187,0.1234,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,robusta_usd_kg_var12m,,0.1124,0.0467,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,cambio_medio_var6m,,0.3687,0.0126,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,cambio_medio_var12m,,0.7674,0.0218,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,arabica_usd_kg_var6m,,1.4110,0.2370,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,arabica_usd_kg_var12m,,1.5284,0.2716,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,chuva_anom_l3,,-0.2440,0.0091,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,chuva_anom_l6,,-0.3252,0.0055,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,tempmin_anom_l3,,0.1213,0.0091,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,tempmin_anom_l6,,0.4864,0.0225,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,oni_l6,,0.9691,0.0458,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,oni_l12,,1.3716,0.1219,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,mes_sen,,-0.3349,0.0026,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,mes_cos,,0.2739,0.0011,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,acum12_passado,,0.0972,0.0219,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,robusta_usd_kg_var6m,,0.4773,0.1214,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,robusta_usd_kg_var12m,,-0.0184,0.0357,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,conab_var_prod_total,H1,-0.6172,0.0598,negativo,negativo,sim,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,conab_bienal_arabica,H5,0.2615,0.0008,negativo,positivo,não,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,cambio_medio_var6m,,0.2457,0.0152,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,cambio_medio_var12m,,0.6230,0.0220,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,arabica_usd_kg_var6m,,1.4601,0.2386,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,arabica_usd_kg_var12m,,1.6129,0.2716,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,chuva_anom_l3,,-0.3242,0.0087,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,chuva_anom_l6,,-0.3019,0.0055,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,tempmin_anom_l3,,0.1969,0.0112,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,tempmin_anom_l6,,0.5654,0.0284,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,oni_l6,,1.0254,0.0568,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,oni_l12,,1.3521,0.1193,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,mes_sen,,-0.2911,0.0030,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,mes_cos,,0.2122,0.0011,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,acum12_passado,,0.0923,0.0271,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,robusta_usd_kg_var6m,,0.4427,0.1298,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,robusta_usd_kg_var12m,,0.0474,0.0481,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,chuva_anom_ba_l3,H8,0.1868,0.0091,negativo,positivo,não,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,chuva_anom_ba_l6,H8,0.1075,0.0045,negativo,positivo,não,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,cambio_medio_var6m,,0.3668,0.0100,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,cambio_medio_var12m,,0.7337,0.0201,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,arabica_usd_kg_var6m,,1.3951,0.2125,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,arabica_usd_kg_var12m,,1.5298,0.2561,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,chuva_anom_l3,,-0.3024,0.0056,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,chuva_anom_l6,,-0.3044,0.0107,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,tempmin_anom_l3,,0.1918,0.0186,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,tempmin_anom_l6,,0.5006,0.0289,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,oni_l6,,0.9291,0.0624,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,oni_l12,,1.3760,0.1082,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,mes_sen,,-0.3174,0.0028,,negativo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,mes_cos,,0.3052,0.0004,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,acum12_passado,,0.0894,0.0249,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,robusta_usd_kg_var6m,,0.4731,0.1254,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,robusta_usd_kg_var12m,,0.0028,0.0463,,positivo,,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,conab_var_prod_total,H1,-0.6157,0.0513,negativo,negativo,sim,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,conab_bienal_arabica,H5,0.2451,0.0059,negativo,positivo,não,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,chuva_anom_ba_l3,H8,0.2044,0.0048,negativo,positivo,não,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,chuva_anom_ba_l6,H8,0.0526,0.0050,negativo,positivo,não,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
```

### `relatorio/tabelas/comparacao_blocos_faseD.csv`

```text
variante,modelo,conjunto,metrica,valor,rotulo
R,logistica,cv,macro_f1,0.7498,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,macro_f1,0.5662,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,acuracia_balanceada,0.5761,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,acuracia,0.6061,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,f1_alta,0.6977,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,auc_roc,0.6957,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,precisao_classe0,0.3846,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,recall_classe0,0.5000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,f1_classe0,0.4348,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,precisao_classe1,0.7500,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,recall_classe1,0.6522,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,f1_classe1,0.6977,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,matriz_real0_previsto0,5.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,matriz_real0_previsto1,5.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,matriz_real1_previsto0,8.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,logistica,teste,matriz_real1_previsto1,15.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,cv,macro_f1,0.6453,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,macro_f1,0.6330,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,acuracia_balanceada,0.6478,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,acuracia,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,f1_alta,0.7442,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,auc_roc,0.7391,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,precisao_classe0,0.4615,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,recall_classe0,0.6000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,f1_classe0,0.5217,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,precisao_classe1,0.8000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,recall_classe1,0.6957,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,f1_classe1,0.7442,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,matriz_real0_previsto0,6.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,matriz_real0_previsto1,4.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,matriz_real1_previsto0,7.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_classificacao,teste,matriz_real1_previsto1,16.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,ridge,cv,rmse,31.2784,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,ridge,cv,mae,22.3427,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,ridge,teste,rmse,32.2740,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,ridge,teste,mae,27.6930,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_regressao,cv,rmse,34.6379,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_regressao,cv,mae,25.1131,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_regressao,teste,rmse,27.3014,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R,rf_regressao,teste,mae,23.0006,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,cv,macro_f1,0.7778,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,macro_f1,0.5417,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,acuracia_balanceada,0.5543,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,acuracia,0.5758,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,f1_alta,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,auc_roc,0.7000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,precisao_classe0,0.3571,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,recall_classe0,0.5000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,f1_classe0,0.4167,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,precisao_classe1,0.7368,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,recall_classe1,0.6087,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,f1_classe1,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,matriz_real0_previsto0,5.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,matriz_real0_previsto1,5.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,matriz_real1_previsto0,9.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,logistica,teste,matriz_real1_previsto1,14.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,cv,macro_f1,0.6486,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,macro_f1,0.6330,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,acuracia_balanceada,0.6478,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,acuracia,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,f1_alta,0.7442,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,auc_roc,0.7391,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,precisao_classe0,0.4615,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,recall_classe0,0.6000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,f1_classe0,0.5217,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,precisao_classe1,0.8000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,recall_classe1,0.6957,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,f1_classe1,0.7442,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,matriz_real0_previsto0,6.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,matriz_real0_previsto1,4.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,matriz_real1_previsto0,7.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_classificacao,teste,matriz_real1_previsto1,16.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,ridge,cv,rmse,31.4397,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,ridge,cv,mae,22.0898,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,ridge,teste,rmse,32.4960,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,ridge,teste,mae,27.8316,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_regressao,cv,rmse,33.2590,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_regressao,cv,mae,23.6015,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_regressao,teste,rmse,34.0707,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C,rf_regressao,teste,mae,27.1820,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,cv,macro_f1,0.7778,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,macro_f1,0.5417,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,acuracia_balanceada,0.5543,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,acuracia,0.5758,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,f1_alta,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,auc_roc,0.6957,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,precisao_classe0,0.3571,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,recall_classe0,0.5000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,f1_classe0,0.4167,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,precisao_classe1,0.7368,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,recall_classe1,0.6087,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,f1_classe1,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,matriz_real0_previsto0,5.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,matriz_real0_previsto1,5.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,matriz_real1_previsto0,9.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,logistica,teste,matriz_real1_previsto1,14.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,cv,macro_f1,0.6453,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,macro_f1,0.6330,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,acuracia_balanceada,0.6478,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,acuracia,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,f1_alta,0.7442,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,auc_roc,0.7435,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,precisao_classe0,0.4615,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,recall_classe0,0.6000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,f1_classe0,0.5217,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,precisao_classe1,0.8000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,recall_classe1,0.6957,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,f1_classe1,0.7442,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,matriz_real0_previsto0,6.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,matriz_real0_previsto1,4.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,matriz_real1_previsto0,7.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_classificacao,teste,matriz_real1_previsto1,16.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,ridge,cv,rmse,31.2309,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,ridge,cv,mae,22.3211,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,ridge,teste,rmse,32.2458,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,ridge,teste,mae,27.9571,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_regressao,cv,rmse,34.6232,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_regressao,cv,mae,25.1021,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_regressao,teste,rmse,27.3038,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+B,rf_regressao,teste,mae,23.0043,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,cv,macro_f1,0.7778,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,macro_f1,0.5417,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,acuracia_balanceada,0.5543,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,acuracia,0.5758,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,f1_alta,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,auc_roc,0.7000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,precisao_classe0,0.3571,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,recall_classe0,0.5000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,f1_classe0,0.4167,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,precisao_classe1,0.7368,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,recall_classe1,0.6087,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,f1_classe1,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,matriz_real0_previsto0,5.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,matriz_real0_previsto1,5.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,matriz_real1_previsto0,9.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,logistica,teste,matriz_real1_previsto1,14.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,cv,macro_f1,0.6975,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,macro_f1,0.6330,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,acuracia_balanceada,0.6478,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,acuracia,0.6667,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,f1_alta,0.7442,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,auc_roc,0.7261,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,precisao_classe0,0.4615,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,recall_classe0,0.6000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,f1_classe0,0.5217,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,precisao_classe1,0.8000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,recall_classe1,0.6957,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,f1_classe1,0.7442,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,matriz_real0_previsto0,6.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,matriz_real0_previsto1,4.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,matriz_real1_previsto0,7.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_classificacao,teste,matriz_real1_previsto1,16.0000,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,ridge,cv,rmse,31.3930,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,ridge,cv,mae,22.0573,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,ridge,teste,rmse,32.4582,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,ridge,teste,mae,28.0691,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_regressao,cv,rmse,33.2430,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_regressao,cv,mae,23.5938,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_regressao,teste,rmse,34.0537,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
R+C+B,rf_regressao,teste,mae,27.1736,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
```

### `relatorio/tabelas/conab_alternancia_arabica.csv`

```text
safra,prod_arabica,var_arabica_pct,sinal,trocas_de_sinal_na_serie,nota
2015,32048.3000,,,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2016,43382.2000,35.3651,1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2017,34249.1000,-21.0526,-1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2018,47483.9000,38.6428,1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2019,34296.3000,-27.7728,-1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2020,48767.1000,42.1935,1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2021,32207.0100,-33.9575,-1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2022,32720.8000,1.5953,1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2023,38904.9000,18.8996,1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2024,39598.4000,1.7826,1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2025,35763.1000,-9.6855,-1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
2026,48213.0000,34.8121,1.0000,8,resultado indicativo: poucas safras e poucos ciclos de bienalidade
```

### `relatorio/tabelas/conab_conferencia_automatica.csv`

```text
safra,levantamento,regra,resultado,detalhe
2015,1,obrigatorias,ok,as 4 colunas preenchidas
2015,1,soma_atual,ok,arábica 33448.6 + conilon 11911.8 - total 45360.4 = -0.00
2015,1,soma_anterior,ok,arábica 32305.5 + conilon 13036.2 - total 45341.6 = 0.10
2015,1,anterior_prod_total,sem_referencia,sem prod_total do último levantamento da safra 2014
2015,1,anterior_prod_arabica,sem_referencia,sem prod_arabica do último levantamento da safra 2014
2015,2,obrigatorias,ok,as 4 colunas preenchidas
2015,2,soma_atual,ok,arábica 32906.2 + conilon 11345.4 - total 44251.6 = 0.00
2015,2,soma_anterior,ok,arábica 32305.7 + conilon 13036.2 - total 45341.8 = 0.10
2015,2,anterior_prod_total,sem_referencia,sem prod_total do último levantamento da safra 2014
2015,2,anterior_prod_arabica,sem_referencia,sem prod_arabica do último levantamento da safra 2014
2015,4,obrigatorias,ok,as 4 colunas preenchidas
2015,4,soma_atual,ok,arábica 32048.3 + conilon 11186.7 - total 43235 = 0.00
2015,4,soma_anterior,ok,arábica 32603.1 + conilon 13036.2 - total 45639.2 = 0.10
2015,4,anterior_prod_total,sem_referencia,sem prod_total do último levantamento da safra 2014
2015,4,anterior_prod_arabica,sem_referencia,sem prod_arabica do último levantamento da safra 2014
2016,1,obrigatorias,ok,as 4 colunas preenchidas
2016,1,soma_atual,ok,arábica 38802.3 + conilon 11732.7 - total 50535 = 0.00
2016,1,soma_anterior,ok,arábica 32048.3 + conilon 11186.7 - total 43235 = 0.00
2016,1,anterior_prod_total,ok,anterior 43235 - último levantamento da safra 2015 (4) 43235 = 0.00
2016,1,anterior_prod_arabica,ok,anterior 32048.3 - último levantamento da safra 2015 (4) 32048.3 = 0.00
2016,2,obrigatorias,ok,as 4 colunas preenchidas
2016,2,soma_atual,ok,arábica 40268.6 + conilon 9399.9 - total 49668.5 = 0.00
2016,2,soma_anterior,ok,arábica 32048.3 + conilon 11186.7 - total 43235 = 0.00
2016,2,anterior_prod_total,ok,anterior 43235 - último levantamento da safra 2015 (4) 43235 = 0.00
2016,2,anterior_prod_arabica,ok,anterior 32048.3 - último levantamento da safra 2015 (4) 32048.3 = 0.00
2016,3,obrigatorias,ok,as 4 colunas preenchidas
2016,3,soma_atual,ok,arábica 41285.8 + conilon 8354.2 - total 49640 = 0.00
2016,3,soma_anterior,ok,arábica 32048.3 + conilon 11186.7 - total 43235 = 0.00
2016,3,anterior_prod_total,ok,anterior 43235 - último levantamento da safra 2015 (4) 43235 = 0.00
2016,3,anterior_prod_arabica,ok,anterior 32048.3 - último levantamento da safra 2015 (4) 32048.3 = 0.00
2016,4,obrigatorias,ok,as 4 colunas preenchidas
2016,4,soma_atual,ok,arábica 43382.2 + conilon 7987 - total 51369.2 = 0.00
2016,4,soma_anterior,ok,arábica 32048.5 + conilon 11186.7 - total 43235.2 = 0.00
2016,4,anterior_prod_total,ok,anterior 43235.2 - último levantamento da safra 2015 (4) 43235 = 0.20
2016,4,anterior_prod_arabica,ok,anterior 32048.5 - último levantamento da safra 2015 (4) 32048.3 = 0.20
2017,1,obrigatorias,ok,as 4 colunas preenchidas
2017,1,soma_atual,ok,arábica 36447.4 + conilon 9132.55 - total 45579.9 = 0.00
2017,1,soma_anterior,ok,arábica 43382.2 + conilon 7987 - total 51369.2 = 0.00
2017,1,anterior_prod_total,ok,anterior 51369.2 - último levantamento da safra 2016 (4) 51369.2 = 0.00
2017,1,anterior_prod_arabica,ok,anterior 43382.2 - último levantamento da safra 2016 (4) 43382.2 = 0.00
2017,2,obrigatorias,ok,as 4 colunas preenchidas
2017,2,soma_atual,ok,arábica 35426.6 + conilon 10136.6 - total 45563.2 = 0.00
2017,2,soma_anterior,ok,arábica 43382.2 + conilon 7987 - total 51369.2 = 0.00
2017,2,anterior_prod_total,ok,anterior 51369.2 - último levantamento da safra 2016 (4) 51369.2 = 0.00
2017,2,anterior_prod_arabica,ok,anterior 43382.2 - último levantamento da safra 2016 (4) 43382.2 = 0.00
2017,3,obrigatorias,ok,as 4 colunas preenchidas
2017,3,soma_atual,ok,arábica 34069.3 + conilon 10705 - total 44774.3 = 0.00
2017,3,soma_anterior,ok,arábica 43382.2 + conilon 7987 - total 51369.2 = 0.00
2017,3,anterior_prod_total,ok,anterior 51369.2 - último levantamento da safra 2016 (4) 51369.2 = 0.00
2017,3,anterior_prod_arabica,ok,anterior 43382.2 - último levantamento da safra 2016 (4) 43382.2 = 0.00
2017,4,obrigatorias,ok,as 4 colunas preenchidas
2017,4,soma_atual,ok,arábica 34249.1 + conilon 10720.9 - total 44970 = 0.00
2017,4,soma_anterior,ok,arábica 43382.2 + conilon 7987 - total 51369.2 = 0.00
2017,4,anterior_prod_total,ok,anterior 51369.2 - último levantamento da safra 2016 (4) 51369.2 = 0.00
2017,4,anterior_prod_arabica,ok,anterior 43382.2 - último levantamento da safra 2016 (4) 43382.2 = 0.00
2018,1,obrigatorias,ok,as 4 colunas preenchidas
2018,1,soma_atual,ok,arábica 43149.7 + conilon 13326.8 - total 56476.4 = 0.00
2018,1,soma_anterior,ok,arábica 34249.1 + conilon 10720.9 - total 44970 = 0.00
2018,1,anterior_prod_total,ok,anterior 44970 - último levantamento da safra 2017 (4) 44970 = 0.00
2018,1,anterior_prod_arabica,ok,anterior 34249.1 - último levantamento da safra 2017 (4) 34249.1 = 0.00
2018,2,obrigatorias,ok,as 4 colunas preenchidas
2018,2,soma_atual,ok,arábica 44333.4 + conilon 13710.2 - total 58043.6 = 0.00
2018,2,soma_anterior,ok,arábica 34249.1 + conilon 10720.9 - total 44970 = 0.00
2018,2,anterior_prod_total,ok,anterior 44970 - último levantamento da safra 2017 (4) 44970 = 0.00
2018,2,anterior_prod_arabica,ok,anterior 34249.1 - último levantamento da safra 2017 (4) 34249.1 = 0.00
2018,3,obrigatorias,ok,as 4 colunas preenchidas
2018,3,soma_atual,ok,arábica 45937.8 + conilon 13968 - total 59905.8 = 0.00
2018,3,soma_anterior,ok,arábica 34249.1 + conilon 10720.9 - total 44970 = 0.00
2018,3,anterior_prod_total,ok,anterior 44970 - último levantamento da safra 2017 (4) 44970 = 0.00
2018,3,anterior_prod_arabica,ok,anterior 34249.1 - último levantamento da safra 2017 (4) 34249.1 = 0.00
2018,4,obrigatorias,ok,as 4 colunas preenchidas
2018,4,soma_atual,ok,arábica 47483.9 + conilon 14173.9 - total 61657.8 = 0.00
2018,4,soma_anterior,ok,arábica 34249.1 + conilon 10720.9 - total 44970 = 0.00
2018,4,anterior_prod_total,ok,anterior 44970 - último levantamento da safra 2017 (4) 44970 = 0.00
2018,4,anterior_prod_arabica,ok,anterior 34249.1 - último levantamento da safra 2017 (4) 34249.1 = 0.00
2019,1,obrigatorias,ok,as 4 colunas preenchidas
2019,1,soma_atual,ok,arábica 37138.2 + conilon 15344.2 - total 52482.4 = 0.00
2019,1,soma_anterior,ok,arábica 47483.9 + conilon 14173.6 - total 61657.5 = 0.00
2019,1,anterior_prod_total,ok,anterior 61657.5 - último levantamento da safra 2018 (4) 61657.8 = -0.30
2019,1,anterior_prod_arabica,ok,anterior 47483.9 - último levantamento da safra 2018 (4) 47483.9 = 0.00
2019,2,obrigatorias,ok,as 4 colunas preenchidas
2019,2,soma_atual,ok,arábica 36981.5 + conilon 13935.1 - total 50916.6 = 0.00
2019,2,soma_anterior,ok,arábica 47483.9 + conilon 14173.6 - total 61657.5 = 0.00
2019,2,anterior_prod_total,ok,anterior 61657.5 - último levantamento da safra 2018 (4) 61657.8 = -0.30
2019,2,anterior_prod_arabica,ok,anterior 47483.9 - último levantamento da safra 2018 (4) 47483.9 = 0.00
2019,3,obrigatorias,ok,as 4 colunas preenchidas
2019,3,soma_atual,ok,arábica 34467.3 + conilon 14524.5 - total 48991.8 = 0.00
2019,3,soma_anterior,ok,arábica 47483.9 + conilon 14173.6 - total 61657.5 = 0.00
2019,3,anterior_prod_total,ok,anterior 61657.5 - último levantamento da safra 2018 (4) 61657.8 = -0.30
2019,3,anterior_prod_arabica,ok,anterior 47483.9 - último levantamento da safra 2018 (4) 47483.9 = 0.00
2019,4,obrigatorias,ok,as 4 colunas preenchidas
2019,4,soma_atual,ok,arábica 34296.3 + conilon 15013 - total 49309.3 = 0.00
2019,4,soma_anterior,ok,arábica 47483.9 + conilon 14173.6 - total 61657.5 = 0.00
2019,4,anterior_prod_total,ok,anterior 61657.5 - último levantamento da safra 2018 (4) 61657.8 = -0.30
2019,4,anterior_prod_arabica,ok,anterior 47483.9 - último levantamento da safra 2018 (4) 47483.9 = 0.00
2020,1,obrigatorias,ok,as 4 colunas preenchidas
2020,1,soma_atual,ok,arábica 44589.9 + conilon 14994 - total 59583.9 = 0.00
2020,1,soma_anterior,ok,arábica 34296.3 + conilon 15013 - total 49309.3 = 0.00
2020,1,anterior_prod_total,ok,anterior 49309.3 - último levantamento da safra 2019 (4) 49309.3 = 0.00
2020,1,anterior_prod_arabica,ok,anterior 34296.3 - último levantamento da safra 2019 (4) 34296.3 = 0.00
2020,3,obrigatorias,ok,as 4 colunas preenchidas
2020,3,soma_atual,ok,arábica 47375.7 + conilon 14252.7 - total 61628.4 = -0.00
2020,3,soma_anterior,ok,arábica 34296.3 + conilon 15013 - total 49309.3 = 0.00
2020,3,anterior_prod_total,ok,anterior 49309.3 - último levantamento da safra 2019 (4) 49309.3 = 0.00
2020,3,anterior_prod_arabica,ok,anterior 34296.3 - último levantamento da safra 2019 (4) 34296.3 = 0.00
2020,4,obrigatorias,ok,as 4 colunas preenchidas
2020,4,soma_atual,ok,arábica 48767.1 + conilon 14310.8 - total 63077.9 = -0.00
2020,4,soma_anterior,ok,arábica 34296.3 + conilon 15013 - total 49309.3 = 0.00
2020,4,anterior_prod_total,ok,anterior 49309.3 - último levantamento da safra 2019 (4) 49309.3 = 0.00
2020,4,anterior_prod_arabica,ok,anterior 34296.3 - último levantamento da safra 2019 (4) 34296.3 = 0.00
2021,1,obrigatorias,ok,as 4 colunas preenchidas
2021,1,soma_atual,ok,arábica 31354.9 + conilon 15366.4 - total 46721.3 = 0.00
2021,1,soma_anterior,ok,arábica 48767.1 + conilon 14310.8 - total 63077.9 = -0.00
2021,1,anterior_prod_total,ok,anterior 63077.9 - último levantamento da safra 2020 (4) 63077.9 = 0.00
2021,1,anterior_prod_arabica,ok,anterior 48767.1 - último levantamento da safra 2020 (4) 48767.1 = 0.00
2021,2,obrigatorias,ok,as 4 colunas preenchidas
2021,2,soma_atual,ok,arábica 33364.8 + conilon 15442.2 - total 48807 = 0.00
2021,2,soma_anterior,sem_referencia,sem conilon ou sem arábica/total para somar
2021,2,anterior_prod_total,ok,anterior 63077.9 - último levantamento da safra 2020 (4) 63077.9 = 0.00
2021,2,anterior_prod_arabica,sem_referencia,anterior vazio
2021,3,obrigatorias,ok,as 4 colunas preenchidas
2021,3,soma_atual,ok,arábica 31860.2 + conilon 16373.5 - total 48233.7 = 0.00
2021,3,soma_anterior,aceita,arábica 48737.2 + conilon 14310.8 - total 63077.9 = -29.90
2021,3,anterior_prod_total,ok,anterior 63077.9 - último levantamento da safra 2020 (4) 63077.9 = 0.01
2021,3,anterior_prod_arabica,revisao,anterior 48737.2 - último levantamento da safra 2020 (4) 48767.1 = -29.90
2021,4,obrigatorias,ok,as 4 colunas preenchidas
2021,4,soma_atual,ok,arábica 32207 + conilon 16445.3 - total 48652.3 = 0.00
2021,4,soma_anterior,aceita,arábica 48737.2 + conilon 14310.8 - total 63077.9 = -29.90
2021,4,anterior_prod_total,ok,anterior 63077.9 - último levantamento da safra 2020 (4) 63077.9 = 0.01
2021,4,anterior_prod_arabica,revisao,anterior 48737.2 - último levantamento da safra 2020 (4) 48767.1 = -29.90
2022,1,obrigatorias,ok,as 4 colunas preenchidas
2022,1,soma_atual,ok,arábica 38783.9 + conilon 16959.2 - total 55743.1 = 0.00
2022,1,soma_anterior,ok,arábica 31423.5 + conilon 16292.5 - total 47716 = 0.00
2022,1,anterior_prod_total,revisao,anterior 47716 - último levantamento da safra 2021 (4) 48652.3 = -936.31
2022,1,anterior_prod_arabica,revisao,anterior 31423.5 - último levantamento da safra 2021 (4) 32207 = -783.51
2022,2,obrigatorias,ok,as 4 colunas preenchidas
2022,2,soma_atual,ok,arábica 35711.9 + conilon 17716.4 - total 53428.3 = 0.00
2022,2,soma_anterior,sem_referencia,sem conilon ou sem arábica/total para somar
2022,2,anterior_prod_total,revisao,anterior 47716 - último levantamento da safra 2021 (4) 48652.3 = -936.31
2022,2,anterior_prod_arabica,sem_referencia,anterior vazio
2022,3,obrigatorias,ok,as 4 colunas preenchidas
2022,3,soma_atual,ok,arábica 32410.2 + conilon 17970.3 - total 50380.5 = 0.00
2022,3,soma_anterior,ok,arábica 31437.3 + conilon 16292.5 - total 47729.8 = 0.00
2022,3,anterior_prod_total,revisao,anterior 47729.8 - último levantamento da safra 2021 (4) 48652.3 = -922.51
2022,3,anterior_prod_arabica,revisao,anterior 31437.3 - último levantamento da safra 2021 (4) 32207 = -769.71
2022,4,obrigatorias,ok,as 4 colunas preenchidas
2022,4,soma_atual,ok,arábica 32720.8 + conilon 18199.3 - total 50920.1 = 0.00
2022,4,soma_anterior,ok,arábica 31437.3 + conilon 16292.5 - total 47729.8 = 0.00
2022,4,anterior_prod_total,revisao,anterior 47729.8 - último levantamento da safra 2021 (4) 48652.3 = -922.51
2022,4,anterior_prod_arabica,revisao,anterior 31437.3 - último levantamento da safra 2021 (4) 32207 = -769.71
2023,1,obrigatorias,ok,as 4 colunas preenchidas
2023,1,soma_atual,ok,arábica 37435.1 + conilon 17508.9 - total 54944 = 0.00
2023,1,soma_anterior,ok,arábica 32720.8 + conilon 18199.3 - total 50920.1 = 0.00
2023,1,anterior_prod_total,ok,anterior 50920.1 - último levantamento da safra 2022 (4) 50920.1 = 0.00
2023,1,anterior_prod_arabica,ok,anterior 32720.8 - último levantamento da safra 2022 (4) 32720.8 = 0.00
2023,2,obrigatorias,ok,as 4 colunas preenchidas
2023,2,soma_atual,ok,arábica 37929.2 + conilon 16813.7 - total 54742.9 = -0.00
2023,2,soma_anterior,ok,arábica 32720.8 + conilon 18199.3 - total 50920.1 = 0.00
2023,2,anterior_prod_total,ok,anterior 50920.1 - último levantamento da safra 2022 (4) 50920.1 = 0.00
2023,2,anterior_prod_arabica,ok,anterior 32720.8 - último levantamento da safra 2022 (4) 32720.8 = 0.00
2023,3,obrigatorias,ok,as 4 colunas preenchidas
2023,3,soma_atual,ok,arábica 38161.8 + conilon 16198.8 - total 54360.6 = 0.00
2023,3,soma_anterior,ok,arábica 32720.8 + conilon 18199.3 - total 50920.1 = 0.00
2023,3,anterior_prod_total,ok,anterior 50920.1 - último levantamento da safra 2022 (4) 50920.1 = 0.00
2023,3,anterior_prod_arabica,ok,anterior 32720.8 - último levantamento da safra 2022 (4) 32720.8 = 0.00
2023,4,obrigatorias,ok,as 4 colunas preenchidas
2023,4,soma_atual,ok,arábica 38904.9 + conilon 16167.4 - total 55072.3 = 0.00
2023,4,soma_anterior,ok,arábica 32720.8 + conilon 18199.3 - total 50920.1 = 0.00
2023,4,anterior_prod_total,ok,anterior 50920.1 - último levantamento da safra 2022 (4) 50920.1 = 0.00
2023,4,anterior_prod_arabica,ok,anterior 32720.8 - último levantamento da safra 2022 (4) 32720.8 = 0.00
2024,1,obrigatorias,ok,as 4 colunas preenchidas
2024,1,soma_atual,ok,arábica 40749.2 + conilon 17333 - total 58082.2 = 0.00
2024,1,soma_anterior,ok,arábica 38904.9 + conilon 16167.4 - total 55072.3 = 0.00
2024,1,anterior_prod_total,ok,anterior 55072.3 - último levantamento da safra 2023 (4) 55072.3 = 0.00
2024,1,anterior_prod_arabica,ok,anterior 38904.9 - último levantamento da safra 2023 (4) 38904.9 = 0.00
2024,2,obrigatorias,ok,as 4 colunas preenchidas
2024,2,soma_atual,ok,arábica 42106.7 + conilon 16707.1 - total 58813.8 = -0.00
2024,2,soma_anterior,ok,arábica 38904.9 + conilon 16167.4 - total 55072.3 = 0.00
2024,2,anterior_prod_total,ok,anterior 55072.3 - último levantamento da safra 2023 (4) 55072.3 = 0.00
2024,2,anterior_prod_arabica,ok,anterior 38904.9 - último levantamento da safra 2023 (4) 38904.9 = 0.00
2024,3,obrigatorias,ok,as 4 colunas preenchidas
2024,3,soma_atual,ok,arábica 39585.2 + conilon 15204.2 - total 54789.4 = -0.00
2024,3,soma_anterior,ok,arábica 38904.9 + conilon 16167.4 - total 55072.3 = 0.00
2024,3,anterior_prod_total,ok,anterior 55072.3 - último levantamento da safra 2023 (4) 55072.3 = 0.00
2024,3,anterior_prod_arabica,ok,anterior 38904.9 - último levantamento da safra 2023 (4) 38904.9 = 0.00
2024,4,obrigatorias,ok,as 4 colunas preenchidas
2024,4,soma_atual,ok,arábica 39598.4 + conilon 14616.7 - total 54215.1 = 0.00
2024,4,soma_anterior,ok,arábica 38904.9 + conilon 16167.4 - total 55072.3 = 0.00
2024,4,anterior_prod_total,ok,anterior 55072.3 - último levantamento da safra 2023 (4) 55072.3 = 0.00
2024,4,anterior_prod_arabica,ok,anterior 38904.9 - último levantamento da safra 2023 (4) 38904.9 = 0.00
2025,1,obrigatorias,ok,as 4 colunas preenchidas
2025,1,soma_atual,ok,arábica 34684.4 + conilon 17130 - total 51814.4 = 0.00
2025,1,soma_anterior,ok,arábica 39598.4 + conilon 14616.7 - total 54215.1 = 0.00
2025,1,anterior_prod_total,ok,anterior 54215.1 - último levantamento da safra 2024 (4) 54215.1 = 0.00
2025,1,anterior_prod_arabica,ok,anterior 39598.4 - último levantamento da safra 2024 (4) 39598.4 = 0.00
2025,2,obrigatorias,ok,as 4 colunas preenchidas
2025,2,soma_atual,ok,arábica 36976.9 + conilon 18698 - total 55674.9 = 0.00
2025,2,soma_anterior,ok,arábica 39598.4 + conilon 14616.7 - total 54215.1 = 0.00
2025,2,anterior_prod_total,ok,anterior 54215.1 - último levantamento da safra 2024 (4) 54215.1 = 0.00
2025,2,anterior_prod_arabica,ok,anterior 39598.4 - último levantamento da safra 2024 (4) 39598.4 = 0.00
2025,3,obrigatorias,ok,as 4 colunas preenchidas
2025,3,soma_atual,ok,arábica 35150.2 + conilon 20053.7 - total 55203.9 = -0.00
2025,3,soma_anterior,ok,arábica 39598.4 + conilon 14616.7 - total 54215.1 = 0.00
2025,3,anterior_prod_total,ok,anterior 54215.1 - último levantamento da safra 2024 (4) 54215.1 = 0.00
2025,3,anterior_prod_arabica,ok,anterior 39598.4 - último levantamento da safra 2024 (4) 39598.4 = 0.00
2025,4,obrigatorias,ok,as 4 colunas preenchidas
2025,4,soma_atual,ok,arábica 35763.1 + conilon 20772.2 - total 56535.3 = 0.00
2025,4,soma_anterior,ok,arábica 39598.4 + conilon 14616.7 - total 54215.1 = 0.00
2025,4,anterior_prod_total,ok,anterior 54215.1 - último levantamento da safra 2024 (4) 54215.1 = 0.00
2025,4,anterior_prod_arabica,ok,anterior 39598.4 - último levantamento da safra 2024 (4) 39598.4 = 0.00
2026,1,obrigatorias,ok,as 4 colunas preenchidas
2026,1,soma_atual,ok,arábica 44091 + conilon 22095.3 - total 66186.3 = 0.00
2026,1,soma_anterior,ok,arábica 35763.1 + conilon 20772.2 - total 56535.3 = 0.00
2026,1,anterior_prod_total,ok,anterior 56535.3 - último levantamento da safra 2025 (4) 56535.3 = 0.00
2026,1,anterior_prod_arabica,ok,anterior 35763.1 - último levantamento da safra 2025 (4) 35763.1 = 0.00
2026,2,obrigatorias,ok,as 4 colunas preenchidas
2026,2,soma_atual,ok,arábica 45772.8 + conilon 20928.3 - total 66701.1 = 0.00
2026,2,soma_anterior,ok,arábica 35763.1 + conilon 20772.2 - total 56535.3 = 0.00
2026,2,anterior_prod_total,ok,anterior 56535.3 - último levantamento da safra 2025 (4) 56535.3 = 0.00
2026,2,anterior_prod_arabica,ok,anterior 35763.1 - último levantamento da safra 2025 (4) 35763.1 = 0.00
2026,3,obrigatorias,ok,as 4 colunas preenchidas
2026,3,soma_atual,ok,arábica 48213 + conilon 19393 - total 67606 = 0.00
2026,3,soma_anterior,ok,arábica 35763.1 + conilon 20772.2 - total 56535.3 = 0.00
2026,3,anterior_prod_total,ok,anterior 56535.3 - último levantamento da safra 2025 (4) 56535.3 = 0.00
2026,3,anterior_prod_arabica,ok,anterior 35763.1 - último levantamento da safra 2025 (4) 35763.1 = 0.00
```

### `relatorio/tabelas/conab_producao_por_safra.csv`

```text
safra,levantamento,data_divulgacao,prod_total,prod_arabica,prod_conilon,prod_ba_total,prod_ba_arabica,var_total_pct
2015,4,2015-12-17,43235.0000,32048.3000,11186.7000,2345.7000,1162.1000,
2016,4,2016-12-22,51369.2000,43382.2000,7987.0000,2093.3000,1267.2000,18.8139
2017,4,2017-12-21,44970.0000,34249.1000,10720.9000,3358.0000,978.0000,-12.4573
2018,4,2018-12-18,61657.8000,47483.9000,14173.9000,4550.2000,1880.2000,37.1087
2019,4,2019-12-17,49309.3000,34296.3000,15013.0000,3000.0000,1200.0000,-20.0275
2020,4,2020-12-17,63077.9000,48767.1000,14310.8000,3986.7000,1866.7000,27.9229
2021,4,2021-12-16,48652.3100,32207.0100,16445.3000,3813.4000,1534.6500,-22.8695
2022,4,2022-12-15,50920.1000,32720.8000,18199.3000,3604.0000,1270.5000,4.6612
2023,4,2023-12-14,55072.3000,38904.9000,16167.4000,3396.7000,1107.6000,8.1543
2024,4,2025-01-21,54215.1000,39598.4000,14616.7000,3067.4000,1116.8000,-1.5565
2025,4,2025-12-04,56535.3000,35763.1000,20772.2000,4434.5000,1144.5000,4.2796
2026,3,2026-09-24,67606.0000,48213.0000,19393.0000,4488.2000,1188.2000,19.5819
```

### `relatorio/tabelas/contexto_chuva_bahia_2026-09.csv`

```text
ponto,mes,chuva_mm_dia,normal_2015_2022_mm_dia,anomalia_mm_dia,z_3m,janela_a5,situacao_a5
DOM_BASILIO,2025-10,1.3100,1.4138,-0.1038,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2025-11,2.8800,3.9188,-1.0388,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2025-12,2.7000,4.0738,-1.3738,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-01,3.4900,3.3000,0.1900,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-02,4.9200,3.0662,1.8537,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-03,3.8900,2.6412,1.2488,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-04,1.0200,2.3825,-1.3625,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-05,0.4800,0.7588,-0.2788,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-06,0.1600,0.7675,-0.6075,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-07,0.4100,0.8600,-0.4500,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-08,0.3100,0.8775,-0.5675,-0.3594,2026-07;2026-08;2026-09,calculado
DOM_BASILIO,2026-09,0.4400,0.3225,0.1175,-0.3594,2026-07;2026-08;2026-09,calculado
PIATA,2025-10,1.1700,2.2675,-1.0975,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2025-11,4.3800,4.3125,0.0675,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2025-12,2.8400,4.3788,-1.5388,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-01,3.0100,3.4550,-0.4450,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-02,3.5900,2.8987,0.6913,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-03,4.8700,3.4538,1.4162,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-04,1.6200,3.7838,-2.1638,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-05,0.8500,1.6212,-0.7712,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-06,0.7200,1.5663,-0.8463,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-07,1.2100,1.6550,-0.4450,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-08,0.6600,1.6250,-0.9650,-0.2650,2026-07;2026-08;2026-09,calculado
PIATA,2026-09,0.9800,0.5100,0.4700,-0.2650,2026-07;2026-08;2026-09,calculado
```

### `relatorio/tabelas/contexto_conab_2026-09.csv`

```text
mes,safra,levantamento,data_divulgacao,brasil_total_mil_sacas,brasil_arabica_mil_sacas,brasil_conilon_mil_sacas,bahia_total_mil_sacas,bahia_arabica_mil_sacas,bienalidade_arabica,fonte
2026-09,2026,3,2026-09-24,67606.0000,48213.0000,19393.0000,4488.2000,1188.2000,positiva,"Conab, levantamentos conferidos (dados públicos)"
```

### `relatorio/tabelas/correlacao_blocos_alvo_treino.csv`

```text
variavel,bloco,n_treino,corr_alvo_alta,corr_alvo_acum_12m
conab_var_prod_total,C,72,-0.1004,-0.2914
conab_bienal_arabica,C,72,0.1140,-0.1179
chuva_anom_ba_l3,B,72,0.0525,0.0015
chuva_anom_ba_l6,B,72,0.0214,0.1085
```

### `relatorio/tabelas/erros_producao_faseD.csv`

```text
modelo,ano,meses,acertos,falsos_positivos,falsos_negativos,rotulo
13_variaveis_faseB,2023,12,4,0,8,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
13_variaveis_faseB,2024,12,12,0,0,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
13_variaveis_faseB,2025,9,3,6,0,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
producao_R,2023,12,5,0,7,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
producao_R,2024,12,12,0,0,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
producao_R,2025,9,5,4,0,leitura não independente: o teste de 2023 em diante já foi visto e a escolha da robusta é posterior a ele
```

### `relatorio/tabelas/inmet_completude.csv`

```text
estacao,ano,meses_validos,meses_totais,pct_meses_validos
A425,2015,12,12,100.0000
A425,2016,11,12,91.6700
A425,2017,10,12,83.3300
A425,2018,12,12,100.0000
A425,2019,12,12,100.0000
A425,2020,12,12,100.0000
A425,2021,3,12,25.0000
A425,2022,12,12,100.0000
A425,2023,6,12,50.0000
A425,2024,11,12,91.6700
A425,2025,0,12,0.0000
A425,2026,0,6,0.0000
A425,2015-2022,84,96,87.5000
A430,2015,12,12,100.0000
A430,2016,10,12,83.3300
A430,2017,9,12,75.0000
A430,2018,12,12,100.0000
A430,2019,12,12,100.0000
A430,2020,12,12,100.0000
A430,2021,10,12,83.3300
A430,2022,12,12,100.0000
A430,2023,12,12,100.0000
A430,2024,10,12,83.3300
A430,2025,0,12,0.0000
A430,2026,0,6,0.0000
A430,2015-2022,89,96,92.7100
A433,2015,12,12,100.0000
A433,2016,8,12,66.6700
A433,2017,12,12,100.0000
A433,2018,12,12,100.0000
A433,2019,12,12,100.0000
A433,2020,12,12,100.0000
A433,2021,10,12,83.3300
A433,2022,12,12,100.0000
A433,2023,12,12,100.0000
A433,2024,12,12,100.0000
A433,2025,10,12,83.3300
A433,2026,0,6,0.0000
A433,2015-2022,90,96,93.7500
```

### `relatorio/tabelas/modelo_producao_resumo_faseD.csv`

```text
item,modelo,nome,valor
variavel,producao,cambio_medio_var6m,1
variavel,producao,cambio_medio_var12m,2
variavel,producao,arabica_usd_kg_var6m,3
variavel,producao,arabica_usd_kg_var12m,4
variavel,producao,chuva_anom_l3,5
variavel,producao,chuva_anom_l6,6
variavel,producao,tempmin_anom_l3,7
variavel,producao,tempmin_anom_l6,8
variavel,producao,oni_l6,9
variavel,producao,oni_l12,10
variavel,producao,mes_sen,11
variavel,producao,mes_cos,12
variavel,producao,acum12_passado,13
variavel,producao,robusta_usd_kg_var6m,14
variavel,producao,robusta_usd_kg_var12m,15
hiperparametro,rf_classificacao,max_depth,2
hiperparametro,rf_classificacao,min_samples_leaf,5
hiperparametro,logistica,C,0.1000
metadado,producao,variante,R
metadado,producao,origem,"decisão dos blocos pela regra 3.3 do pré-registro, notas de CV do RF (macro-F1 agrupado): R 0.6453; R+C 0.6486; R+B 0.6453; R+C+B 0.6975; variante decidida: R. A base R (13 variáveis da Fase B mais robusta_usd_kg_var6m e robusta_usd_kg_var12m) foi escolhida depois da avaliação no teste (escolha posterior ao teste, não independente)"
metadado,producao,modelo_final,rf_classificacao
metadado,producao,modelo_comparacao,logistica
metadado,producao,treino_sha256,a35ca321c7df2d62c0a91caf75c11dbe7aa27367ba7f9f7dbaa759af5640fa20
metadado,producao,treino_linhas,72
```

### `relatorio/tabelas/monitoramento_drift_producao_2026-09.csv`

```text
mes,variavel,valor,media_treino,desvio_treino,z,limite_z,alerta
2026-09,cambio_medio_var6m,-1.6611,3.7984,11.0224,-0.4953,3,ok
2026-09,cambio_medio_var12m,-4.1491,9.7460,16.6208,-0.8360,3,ok
2026-09,arabica_usd_kg_var6m,-1.4925,4.5682,13.6749,-0.4432,3,ok
2026-09,arabica_usd_kg_var12m,-17.7803,5.7713,20.3791,-1.1557,3,ok
2026-09,chuva_anom_l3,0.5756,-0.1170,1.2613,0.5491,3,ok
2026-09,chuva_anom_l6,0.4744,-0.1006,1.2669,0.4538,3,ok
2026-09,tempmin_anom_l3,0.1934,0.0489,1.3423,0.1077,3,ok
2026-09,tempmin_anom_l6,-0.5831,0.1462,1.3668,-0.5336,3,ok
2026-09,oni_l6,0.1100,0.2885,0.8982,-0.1987,3,ok
2026-09,oni_l12,-0.4300,0.4140,0.8630,-0.9780,3,ok
2026-09,mes_sen,-1.0000,-0.0000,0.7071,-1.4142,3,ok
2026-09,mes_cos,-0.0000,-0.0000,0.7071,-0.0000,3,ok
2026-09,acum12_passado,-17.8015,6.8626,13.4217,-1.8376,3,ok
2026-09,robusta_usd_kg_var6m,-5.3846,2.8327,14.8016,-0.5552,3,ok
2026-09,robusta_usd_kg_var12m,-20.8155,2.2168,21.5477,-1.0689,3,ok
```

### `relatorio/tabelas/politica_alertas_teste.csv`

```text
mes,proba_alta_rf,classe_rf,classe_logistica,estado,alertas,alvo_alta,resultado,rotulo,z_cambio_medio_var6m,z_cambio_medio_var12m,z_arabica_usd_kg_var6m,z_arabica_usd_kg_var12m,z_chuva_anom_l3,z_chuva_anom_l6,z_tempmin_anom_l3,z_tempmin_anom_l6,z_oni_l6,z_oni_l12,z_mes_sen,z_mes_cos,z_acum12_passado,z_robusta_usd_kg_var6m,z_robusta_usd_kg_var12m
2023-01,0.1747,0,0,tendência de queda,,0,acerto,leitura não independente,-0.6275,-0.9488,-1.7344,-1.4484,-0.1181,-0.0173,0.0155,1.5113,-1.1005,-1.3604,0.7071,1.2247,0.1265,-0.4665,-0.6949
2023-02,0.1370,0,0,tendência de queda,,0,acerto,leitura não independente,-0.2945,-0.6152,-1.3964,-1.1660,-0.0081,0.1260,-1.5006,-1.2833,-1.1896,-1.2677,1.2247,0.7071,-0.1441,-0.5543,-0.3340
2023-03,0.1393,0,0,tendência de queda,,0,acerto,leitura não independente,-0.3888,-0.2920,-1.5735,-0.9719,2.2096,0.7577,-0.2641,-1.8901,-1.2898,-1.3719,1.4142,0.0000,-0.4694,-0.4935,0.0187
2023-04,0.3185,0,0,tendência de queda,,0,acerto,leitura não independente,-0.7431,-0.2555,-0.6520,-0.9458,2.7381,-0.1305,-0.0178,-0.0560,-1.3120,-1.4762,1.2247,-0.7071,-0.6967,0.6420,0.4240
2023-05,0.4053,0,0,sem indicação,A2,1,sem indicação,leitura não independente,-0.8467,-0.5527,-0.1326,-1.0440,-1.7256,-0.0210,0.2732,-1.5449,-1.2341,-1.4415,0.7071,-1.2247,-0.8366,1.9944,0.7762
2023-06,0.4291,0,0,sem indicação,A2,1,sem indicação,leitura não independente,-1.0209,-0.8218,-0.4288,-1.4713,-0.7918,2.1868,0.6169,-0.3306,-1.1005,-1.3256,0.0000,-1.4142,-0.8508,2.6429,1.1536
2023-07,0.3298,0,0,tendência de queda,,1,erro,leitura não independente,-1.0422,-1.2222,-0.7991,-1.4751,1.4678,2.7130,-0.6084,-0.0887,-0.9335,-1.2908,-0.7071,-1.2247,-0.9862,2.0075,1.1571
2023-08,0.3399,0,0,tendência de queda,,1,erro,leitura não independente,-0.8151,-0.8669,-1.6925,-1.7752,-0.6317,-1.7308,0.0118,0.1971,-0.6886,-1.3835,-1.2247,-0.7071,-1.0563,1.1657,0.5300
2023-09,0.3428,0,0,tendência de queda,,1,erro,leitura não independente,-0.8225,-0.9310,-1.6026,-1.8218,-0.0713,-0.8012,-0.1475,0.5346,-0.4436,-1.4878,-1.4142,-0.0000,-1.0786,0.9011,0.4065
2023-10,0.2747,0,0,tendência de queda,,1,erro,leitura não independente,-0.2631,-0.7989,-1.7937,-1.4334,0.4575,1.4483,-0.1691,-0.6687,-0.1096,-1.5110,-1.2247,0.7071,-1.1782,-0.0059,0.6127
2023-11,0.2290,0,0,tendência de queda,,1,erro,leitura não independente,-0.4985,-1.0157,-1.0879,-0.6679,0.3477,-0.6418,1.6434,-0.0597,0.1910,-1.4299,-0.7071,1.2247,-1.1925,-0.1914,1.3986
2023-12,0.5757,1,0,sem indicação,A2;A3,1,sem indicação,leitura não independente,-0.2593,-0.9826,-0.2060,-0.2620,-0.2724,-0.0839,1.3291,-0.2160,0.4916,-1.2908,-0.0000,1.4142,-1.1870,-0.0056,2.0251
2024-01,0.6466,1,1,sem indicação,A2,1,sem indicação,leitura não independente,-0.1299,-0.9176,0.0085,-0.3800,0.6490,0.4425,1.8892,-0.2373,0.7922,-1.1170,0.7071,1.2247,-1.1444,0.8905,2.3927
2024-02,0.5731,1,1,sem indicação,A2,1,sem indicação,leitura não independente,-0.2319,-0.8275,0.5179,-0.7293,-2.9594,0.3332,-0.4017,1.5426,1.0705,-0.8621,1.2247,0.7071,-1.0667,1.3564,2.1061
2024-03,0.6250,1,1,sem indicação,A2,1,sem indicação,leitura não independente,-0.2654,-0.8535,0.6771,-0.5736,-1.4018,-0.2842,1.5835,1.2340,1.3488,-0.6072,1.4142,0.0000,-0.8925,2.1101,2.4842
2024-04,0.8382,1,1,sem indicação,A1,1,sem indicação,leitura não independente,-0.2294,-0.4552,1.8688,-0.0795,-0.1062,0.6331,0.0865,1.7841,1.6160,-0.2596,1.2247,-0.7071,-0.6300,3.9602,2.9546
2024-05,0.8713,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.0901,-0.4050,0.8931,-0.0505,-1.7276,-2.9592,0.5042,-0.4657,1.7942,0.0533,0.7071,-1.2247,-0.3258,3.1616,2.2004
2024-06,0.9203,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.5665,0.0801,0.9712,0.6939,0.8792,-1.4084,1.2278,1.4839,1.8944,0.3661,0.0000,-1.4142,-0.0953,3.2205,2.4329
2024-07,0.9281,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.8140,0.3425,1.6291,1.3257,-0.4469,-0.1187,1.0362,0.0137,1.7274,0.6790,-0.7071,-1.2247,0.2924,2.8551,3.0681
2024-08,0.9334,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.7303,0.2101,1.5100,1.6701,-0.8438,-1.7328,1.2913,0.4239,1.3822,0.9686,-1.2247,-0.7071,0.7282,2.5070,3.2385
2024-09,0.9272,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.6783,0.1504,2.0612,2.2248,-0.2160,0.8623,1.8771,1.1345,0.9926,1.2583,-1.4142,-0.0000,1.1762,2.8913,4.3170
2024-10,0.9331,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.5310,0.0780,0.8177,2.2006,-0.0064,-0.4578,2.2838,0.9463,0.5361,1.5364,-1.2247,0.7071,1.6610,0.8628,3.9180
2024-11,0.9193,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.8468,0.5299,2.0267,2.3903,-0.1894,-0.8530,-1.2845,1.1969,0.1576,1.7218,-0.7071,1.2247,1.9218,1.3806,3.8161
2024-12,0.9166,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.8473,0.8877,2.4549,2.7982,-0.8195,-0.2279,1.0385,1.7722,-0.1208,1.8261,-0.0000,1.4142,2.4389,0.8896,3.3584
2025-01,0.9027,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.4408,0.7694,2.4259,3.3833,0.6292,-0.0193,1.5502,2.1716,-0.2544,1.6523,0.7071,1.2247,3.2396,0.7799,2.9578
2025-02,0.8607,1,1,sem indicação,A1,1,sem indicação,leitura não independente,0.0034,0.3846,3.8428,4.4638,1.1475,-0.2015,0.9077,-1.3327,-0.3657,1.2931,1.2247,0.7071,4.4200,1.3512,3.2336
2025-03,0.8851,1,1,sem indicação,A1,1,sem indicação,leitura não independente,-0.0087,0.3399,3.0116,4.3045,-0.4147,-0.8288,0.9931,0.9486,-0.4548,0.8875,1.4142,0.0000,5.2848,0.2649,2.4712
2025-04,0.8836,1,1,sem indicação,A1,0,sem indicação,leitura não independente,-0.0872,0.1815,2.7109,2.8547,-1.1171,0.6134,0.4628,1.4512,-0.5327,0.4125,1.2247,-0.7071,5.4647,0.5547,1.2137
2025-05,0.8497,1,1,sem indicação,A1,0,sem indicação,leitura não independente,-0.5629,0.0400,1.8967,3.2811,-3.9891,1.1294,0.3496,0.8201,-0.6440,0.0185,0.7071,-1.2247,5.6166,0.1613,1.2756
2025-06,0.7241,1,1,sem indicação,A1,0,sem indicação,leitura não independente,-1.1629,-0.4099,0.0910,1.9823,-0.5123,-0.4258,0.8087,0.9040,-0.7999,-0.2712,0.0000,-1.4142,5.2911,-1.3433,-0.2782
2025-07,0.4703,0,0,sem indicação,A1;A2,0,sem indicação,leitura não independente,-1.0878,-0.6010,-0.9239,1.0236,1.7334,-1.1250,1.4236,0.3832,-0.8333,-0.4102,-0.7071,-1.2247,4.7418,-2.3393,-1.1233
2025-08,0.4807,0,1,sem indicação,A1;A2;A3,0,sem indicação,leitura não independente,-0.8461,-0.7009,-1.1178,1.6932,-0.1342,-3.9843,2.0084,0.2721,-0.5661,-0.5261,-1.2247,-0.7071,4.0227,-1.8426,-0.4365
2025-09,0.5490,1,1,sem indicação,A1;A2,0,sem indicação,leitura não independente,-0.9436,-0.7755,-0.4078,1.8897,0.4005,-0.5229,-1.8144,0.7230,-0.4102,-0.6188,-1.4142,-0.0000,3.5526,-1.4144,-0.6863
```

### `relatorio/tabelas/previsao_producao_2026-09.csv`

```text
mes,janela_prevista,modelo,papel,variaveis,classe_prevista,proba_alta,estado,rotulo,aviso
2026-09,2026-10 a 2027-09,rf_classificacao,final (produção),15,queda,0.1564,tendência de queda,indicativa,"previsão indicativa: modelo com desempenho modesto (teste com 33 linhas, cerca de 3 janelas independentes); não é recomendação de compra, venda ou estocagem"
2026-09,2026-10 a 2027-09,logistica,comparação (produção),15,queda,0.1096,,indicativa,"previsão indicativa: modelo com desempenho modesto (teste com 33 linhas, cerca de 3 janelas independentes); não é recomendação de compra, venda ou estocagem"
2026-09,2026-10 a 2027-09,rf_classificacao,"referência (13 variáveis, Fase B)",13,queda,0.1638,,indicativa,"previsão indicativa: modelo com desempenho modesto (teste com 33 linhas, cerca de 3 janelas independentes); não é recomendação de compra, venda ou estocagem"
```

### `relatorio/tabelas/validacao_power_inmet.csv`

```text
estacao,ponto,meses_em_comum,primeiro_mes_comum,ultimo_mes_comum,corr_chuva,corr_anomalia,vies_mm_dia
A433,BRUMADO,124,2015-01,2025-10,0.8775,0.8410,0.2558
A430,PIATA,111,2015-01,2024-10,0.7203,0.6574,0.2013
```

## Anexo D. Histórico de commits até este pacote

```text
2fcd674 2026-12-11T17:08:51-03:00 docs: preregister phase D hypotheses, features, decision rule and alert policy
2e3481f 2026-12-11T17:19:04-03:00 docs: amend constitution to v1.3.0 for phase D
97ff2ca 2026-12-11T17:19:04-03:00 docs: add phase D prompt and phase C reproduction hashes
a99f526 2026-12-11T17:19:04-03:00 docs: add phase D spec and plan
f32e310 2026-12-11T17:32:14-03:00 docs: add operational definitions to phase D preregistration
4e1af2a 2026-12-11T17:34:03-03:00 chore: ignore local report drafts folder
3c761de 2026-12-11T17:34:03-03:00 chore: add pdfplumber to requirements and lock
884d5e1 2026-12-11T18:03:52-03:00 docs: add second addendum to phase D preregistration
e42f344 2026-12-11T18:10:27-03:00 docs: update phase D plan and tasks with approved decisions
8ade6e8 2026-12-11T18:19:30-03:00 docs: add destructive git command rules to phase D conventions
b86ecd7 2026-12-11T18:50:23-03:00 feat: adopt robusta variant as production model
5eeba67 2026-12-11T19:08:57-03:00 docs: finalize fase D planning artifacts
4b2b7fa 2026-12-11T19:20:06-03:00 feat: add conservative alert policy
e57c840 2026-12-11T19:57:26-03:00 docs: restore accents lost in 4b2b7fa
311168e 2026-12-11T19:58:14-03:00 feat: add bahia semiarid and chapada diamantina climate data
ed31ba6 2026-12-11T21:31:48-03:00 feat: add conab crop surveys with as-of rule
2035e22 2026-12-11T21:44:58-03:00 feat: add phase D dataset, exploratory analysis and block decision
16dfb74 2026-12-11T22:00:43-03:00 feat: add production forecast with alerts
2b4b4f4 2026-12-11T22:00:50-03:00 feat: add family context tab to dashboard
```
