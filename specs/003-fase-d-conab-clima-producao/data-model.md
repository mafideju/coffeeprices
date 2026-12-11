# Modelo de dados: Fase D

Arquivos novos e colunas. Nada do que existe muda: `dataset_mensal.csv`, as tabelas da Fase B e C e os modelos anteriores continuam como estão. Pastas: `dados/brutos/`, `dados/processados/`, `relatorio/tabelas/`, `relatorio/figuras/`.

## 1. Conab

### `dados/brutos/conab/boletins.csv` (montado pelo autor)

| Coluna | Descrição |
|---|---|
| `safra` | Ano da safra (safra 2026 = colheita de 2026) |
| `levantamento` | 1 a 4 |
| `url` | Endereço do PDF |
| `data_divulgacao` | AAAA-MM-DD, divulgação pública |
| `data_aproximada` | sim ou não |
| `fonte_da_data` | Página da Conab ou notícia oficial usada para a data |

### `dados/brutos/conab/conab_extraido.csv` (rascunho do `pdfplumber`, fora do Git)

Mesmas colunas de `conab_levantamentos.csv`, sempre com `conferido = não`. O autor confere cada linha contra o PDF e a leva para `conab_levantamentos.csv` com `conferido = sim`; só essa tabela vale.

### `dados/brutos/conab/conab_levantamentos.csv` (produção em mil sacas beneficiadas; versionada com `git add -f`, assim como `boletins.csv`)

| Coluna | Descrição |
|---|---|
| `safra`, `levantamento` | Chave (única) |
| `data_divulgacao`, `data_aproximada` | Como em `boletins.csv` |
| `prod_total`, `prod_total_anterior` | Brasil, café total: safra atual e safra anterior, como impressos no boletim |
| `prod_arabica`, `prod_arabica_anterior` | Brasil, arábica |
| `prod_conilon`, `prod_conilon_anterior` | Brasil, conilon |
| `prod_ba_total`, `prod_ba_total_anterior` | Bahia, café total (contexto) |
| `prod_ba_arabica`, `prod_ba_arabica_anterior` | Bahia, arábica (contexto) |
| `url`, `pagina`, `sha256_pdf` | Origem de cada linha |
| `conferido` | sim ou não |

**Regras de validação** (`conab_validacao.csv`): |arábica + conilon − total| ≤ 1,0 mil sacas (falha); `data_divulgacao` em ordem crescente por (safra, levantamento) (falha); `prod_total_anterior` contra o último levantamento da safra anterior (só relata); levantamentos faltantes (lista); `conferido = sim` em 100% das linhas (falha ao montar o dataset); cobertura do último levantamento divulgado antes de 2016-01 até o mais recente na data da coleta.

### `relatorio/tabelas/conab_validacao.csv`

`regra`, `safra`, `levantamento`, `valor`, `limite`, `resultado` (ok, falha, relato).

## 2. Clima da Bahia

### `dados/brutos/clima_pontos_bahia.csv` (NASA POWER)

`ponto` (DOM_BASILIO, PIATA, BRUMADO), `mes`, `chuva_mm_dia`, `temp_min_c`, `temp_max_c`. De 2015-01 ao último mês disponível. `-999` vira ausente.

### `dados/brutos/inmet/` e `dados/brutos/inmet_mensal.csv`

CSV horários das estações A433, A430 (e A425, opcional), copiados dos ZIPs anuais (cache fora do repositório; SHA-256 de cada ZIP impresso e gravado). `inmet_mensal.csv`: `estacao`, `mes`, `chuva_mm_dia`, `chuva_total_mm`, `temp_max_c`, `temp_min_c`, `pct_horas_chuva`, `mes_valido` (≥ 80% das horas com registro de chuva).

### `relatorio/tabelas/inmet_completude.csv`

`estacao`, `ano`, `meses_validos`, `meses_totais`, `pct_meses_validos`; mais linhas de resumo por estação para 2015 a 2022.

## 3. Dataset: `dados/processados/dataset_mensal_faseD.csv`

Todas as colunas e linhas de `dataset_mensal.csv` (129 linhas, 2016-01 a 2026-09; sem alteração de valor), mais:

| Coluna | Tipo | Definição |
|---|---|---|
| `conab_var_prod_total` | modelo (bloco C) | 100 × (`prod_total` / `prod_total_anterior` − 1) do levantamento mais recente com `data_divulgacao` ≤ último dia do mês |
| `conab_bienal_arabica` | modelo (bloco C) | +1 se `prod_arabica` > `prod_arabica_anterior`, −1 se menor, 0 se igual (mesmo levantamento) |
| `chuva_anom_ba_l3` | modelo (bloco B) | Média simples da chuva de DOM_BASILIO e PIATA (exige os dois pontos no mês, `skipna=False`; se um faltar, a média do mês fica ausente, adendo 3.7d), anomalia (média do mesmo mês em 2015 a 2022), defasagem de 3 meses |
| `chuva_anom_ba_l6` | modelo (bloco B) | Igual, defasagem de 6 meses |
| `conab_safra_ref` | auxiliar | Safra do levantamento usado |
| `conab_lev_ref` | auxiliar | Número do levantamento usado |
| `conab_data_divulgacao_ref` | auxiliar | Data de divulgação do levantamento usado |
| `conab_meses_desde_divulgacao` | auxiliar | Meses de calendário entre o mês da `data_divulgacao` e o mês da linha (pré-registro 3.6, item a) |

Colunas auxiliares nunca entram em modelo (teste em `test_blocos.py` e na T061). O `19` imprime quantos ausentes cada coluna nova tem e em quais linhas.

## 4. Modelo de produção

### `dados/processados/modelo_producao.joblib`

`{"pipelines": {"rf_classificacao": Pipeline, "logistica": Pipeline}, "variaveis": [...], "hiperparametros": {...}}`. Pipeline = `StandardScaler` (passo `padronizar`) + modelo (passo `modelo`), como nas fases anteriores.

### `dados/processados/modelo_producao.json`

| Campo | Descrição |
|---|---|
| `variaveis` | Lista de variáveis do modelo (15, 17 ou 19, conforme a decisão) |
| `variante` | R, R+C, R+B ou R+C+B |
| `hiperparametros` | Por modelo (`rf_classificacao`, `logistica`) |
| `origem` | Texto: decisão pela regra 3.3, nota de CV de cada variante |
| `modelo_final`, `modelo_comparacao` | `rf_classificacao`, `logistica` |
| `treino_sha256` | SHA-256 dos dados de treino (colunas usadas, serialização fixa) |
| `treino_linhas` | 72 |
| `data_geracao` | Único campo do JSON que pode diferir entre rodadas |

### `relatorio/tabelas/modelo_producao_resumo_faseD.csv` (versionado)

Gravado pelo `21` completo (US5), junto com o modelo final. É o que o painel lê; `modelo_producao.*` ficam em `dados/`, fora do Git, como os modelos das Fases B e C.

| Coluna | Descrição |
|---|---|
| `item` | `variavel`, `hiperparametro` ou `metadado` |
| `modelo` | `todos` (variáveis), `rf_classificacao` ou `logistica` (hiperparâmetros), `producao` (metadados) |
| `nome` | Nome da variável (na ordem do JSON), do hiperparâmetro (`max_depth`, `min_samples_leaf`, `C`) ou do metadado (`variante`, `origem`, `modelo_final`, `modelo_comparacao`, `treino_sha256`, `treino_linhas`) |
| `valor` | Valor em texto |

Não tem `data_geracao`: o arquivo fica byte a byte igual entre rodadas (SC-D09) e bate com o JSON, campo a campo (testado na T077).

## 5. Tabelas novas (`relatorio/tabelas/`)

| Arquivo | Script | Conteúdo |
|---|---|---|
| `conab_validacao.csv` | 17 | Validações da seção 1 |
| `inmet_completude.csv` | 18 | Completude por estação e ano |
| `conab_producao_por_safra.csv` | 20 | Safras 2015 a 2026: Brasil, arábica, conilon, Bahia e Bahia arábica; variação %; sinal da bienalidade; levantamento e data usados |
| `conab_alternancia_arabica.csv` | 20 | Sinal da variação anual do arábica e contagem de trocas de sinal |
| `correlacao_blocos_alvo_treino.csv` | 20 | Pearson das 4 variáveis novas com `alvo_alta` e `alvo_acum_12m` no treino |
| `validacao_power_inmet.csv` | 20 | Por estação: meses válidos em comum, correlação da chuva mensal, correlação das anomalias, viés médio (mm/dia) |
| `modelo_producao_resumo_faseD.csv` | 21 | Resumo do modelo de produção (variáveis, hiperparâmetros e metadados), lido pelo painel |
| `comparacao_blocos_faseD.csv` | 21 | Notas de CV (todas as configurações) e métricas de teste (marcadas "leitura não independente") das 4 variantes |
| `coeficientes_importancias_faseD.csv` | 21 | Coeficientes padronizados da logística e importâncias do RF, todas as variantes; sinal esperado contra obtido para as variáveis novas |
| `erros_producao_faseD.csv` | 21 | Erros por ano e tipo, modelo de produção contra o de 13 variáveis |
| `decisao_blocos_faseD.txt` | 21 | Notas, aplicação da regra e decisão |
| `previsao_producao_AAAA-MM.csv` | 22 | Classe e probabilidade de alta do RF final e da logística, e do modelo de 13 variáveis como referência |
| `alertas_AAAA-MM.csv` | 22 | Estado do mês e alertas (código, texto, valor, `muda_estado`) |
| `monitoramento_drift_producao_AAAA-MM.csv` | 22 | z das variáveis de produção contra média e desvio do treino |
| `contexto_conab_AAAA-MM.csv` | 22 | Último levantamento (Brasil, arábica, conilon, Bahia, Bahia arábica; data; bienalidade) |
| `contexto_chuva_bahia_AAAA-MM.csv` | 22 | Chuva dos últimos 12 meses em DOM_BASILIO e PIATA contra o normal 2015 a 2022; z de 3 meses |
| `politica_alertas_teste.csv` | 21 | Estado de cada um dos 33 meses do teste com o modelo de produção da US2 (variante R), acertos, erros e "sem indicação" (leitura não independente; limiares não ajustados). Registra o que o autor viu antes da decisão dos blocos e não é regravado |
| `politica_alertas_teste_final.csv` | 21 | Só se o modelo final não for R: o mesmo com o modelo final. Se for R, o `21` só confere que é idêntico ao anterior (e não grava) |

## 6. Figuras novas (`relatorio/figuras/`)

`20_conab_producao_bienalidade.png`, `21_conab_vs_alvo.png`, `22_validacao_power_inmet.png`, `23_chuva_bahia_anomalias.png` (script 20); `24_comparacao_blocos_cv.png` (script 21); `25_painel_previsao_producao.png` e `26_painel_contexto_familia.png` (capturas do autor).

## 7. Entidades de domínio

- **Alerta**: `{"codigo": "A1".."A5", "texto": str, "valor": float | None, "muda_estado": bool}`.
- **Resultado da política**: `{"estado": "tendência de queda" | "tendência de alta" | "sem indicação", "alertas": [Alerta...]}`.
- **Notas das variantes** (entrada de `blocos.decidir`): `{"R": float, "R+C": float, "R+B": float, "R+C+B": float}`, macro-F1 agrupado do RF de classificação na configuração escolhida.
- **Decisão**: `{"variante": str, "blocos": ["C"?, "B"?], "motivo": str}`.

## 8. Transições de estado do mês

```text
P ≤ 0,40            -> tendência de queda
P ≥ 0,65            -> tendência de alta
0,40 < P < 0,65     -> sem indicação (A2)
A1 ou A3 ativos     -> sem indicação (sobrepõe os dois primeiros)
A4 e A5             -> só informativos, sem mudar o estado
```

Estado de entrada para o `22`: probabilidade de alta do RF de produção; classes previstas do RF e da logística; z das variáveis de produção; idade do levantamento; defasagem da chuva da Bahia; z da chuva de 3 meses por ponto e indicação de estação seca.
