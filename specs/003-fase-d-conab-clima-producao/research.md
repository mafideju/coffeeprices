# Pesquisa e decisões técnicas: Fase D

Cada decisão tem o que foi escolhido, o motivo e as alternativas descartadas. As decisões D2, D3 e D6 dependem de confirmação do autor antes de qualquer cálculo com o alvo.

## D1. Módulos auxiliares sem prefixo numérico

- **Decisão**: criar `src/alertas.py`, `src/conab_asof.py`, `src/clima_bahia.py` e `src/blocos.py` com funções puras (sem classes, sem leitura de arquivo dentro da lógica). Os scripts `17` a `23` leem e gravam arquivos e chamam essas funções.
- **Motivo**: os testes exigidos (regra "as-of", bordas de alerta, leitor do INMET, regra de decisão) precisam importar a função sem executar o script. O `pytest.ini` já tem `pythonpath = src`. Um arquivo `17_...py` só é importável por `importlib`, como o `15` faz com o `09`.
- **Alternativas**: pôr a lógica nos scripts numerados e testar por `importlib` (funciona, mas deixa o `import` dos testes frágil e mistura E/S com regra); criar um pacote com subpastas (excesso para o nível do projeto, contra o princípio IV).

## D2. Anomalia climática da Bahia: função nova com teste de equivalência (aprovada pelo autor em 2026-12-11)

- **Fato verificado**: no `06_montar_dataset.py`, a anomalia é calculada inline no `main()`: média do mês no período `ano <= ANO_FIM_TREINO` (2022) sobre a série que começa em 2015, e a variável é `valor − média do mesmo mês`; as defasagens vêm de `shift(lag)`. Não existe função reutilizável, e o `06` não pode mudar (regra 3).
- **Decisão**: `clima_bahia.anomalia_mensal(serie_mensal, ano_fim_climatologia)` implementa a mesma conta, na **mesma ordem de operações do `06`** (média por mês do ano com `groupby(...).mean()` sobre `ano <= ano_fim_climatologia`; anomalia = valor − `map` da média; defasagem por `shift`), e `clima_bahia.defasar(serie, meses)` usa `shift`.
- **Teste de igualdade** (diferença máxima 1e-12): aplica a função à média simples dos 4 pontos originais (`clima_pontos.csv`, agrupado por mês como no `03`; conferido também contra `clima_regioes.csv`) e exige reproduzir, no `dataset_mensal.csv`: `chuva_anom`, `tempmin_anom` e as defasagens `chuva_anom_l3`, `chuva_anom_l6`, `tempmin_anom_l3` e `tempmin_anom_l6`. Só leitura dos arquivos reais.
- **Variável de H8**: média simples de `chuva_mm_dia` de DOM_BASILIO e PIATA por mês, depois anomalia e `shift` de 3 e 6 meses. A cobertura 2015-01 em diante garante defasagem de 6 meses já em 2016-01.
- **Alternativas descartadas**: editar o `06` para extrair uma função (proibido); copiar a conta sem teste (permite divergência silenciosa).

## D3. Leitura dos PDFs da Conab com `pdfplumber` (aprovado pelo autor em 2026-12-11)

- **Decisão**: o `pdfplumber` entra (0.11.10, instalado com o `requirements-lock.txt` como restrição, sem mudar nenhum pacote existente; `pillow` continua 12.3.0; `pip check` limpo). Registrado no `requirements.txt` e no `requirements-lock.txt` (commit `3c761de`), junto das dependências indiretas `pdfminer.six`, `pypdfium2`, `cryptography`, `cffi` e `pycparser`. Sem a restrição, o `pip` teria atualizado o `pillow` para 13.0.0, o que o plano evita.
- **A extração não dispensa a conferência.** O `17` (a) lê `boletins.csv` montado pelo autor; (b) baixa os PDFs para `dados/brutos/conab/pdf/` e grava o SHA-256 (com `--offline`, só processa os que já estão na pasta); (c) localiza as 3 tabelas "Comparativo de área em produção, produtividade e produção" e extrai as linhas BRASIL e BA para um **rascunho** `dados/brutos/conab/conab_extraido.csv`, sempre com `conferido = não`; (d) valida `conab_levantamentos.csv` e grava `conab_validacao.csv`. Se a extração de um boletim falhar, o autor transcreve; o script nunca preenche valor nem grava `conferido = sim`.
- **Quem promove**: o autor confere cada linha do rascunho contra o PDF e a leva para `conab_levantamentos.csv` com `conferido = sim`. Linha com `conferido ≠ sim` não vale: o `19` não a usa e **interrompe** (usar só as conferidas e seguir poderia trocar um levantamento por um mais antigo e mudar a variável sem aviso); o `17` lista as linhas pendentes.
- **Plano B** (série histórica): só com aprovação explícita do autor.
- **Datas**: valem a data de divulgação pública, nunca a do rodapé do boletim; se só o mês for conhecido, último dia do mês e `data_aproximada = sim`.
- **Git (decisão do autor)**: quando existirem, `dados/brutos/conab/boletins.csv` e `dados/brutos/conab/conab_levantamentos.csv` são versionados com `git add -f` (pequenos, públicos e de curadoria manual; `dados/` continua no `.gitignore`). Os PDFs e o rascunho `conab_extraido.csv` ficam fora do Git; os PDFs entram no snapshot do autor, e o SHA-256 de cada um fica em `conab_levantamentos.csv`.

## D4. NASA POWER da Bahia

- **Fato verificado**: o `03` usa o endpoint `https://power.larc.nasa.gov/api/temporal/monthly/point`, `community=ag`, parâmetros `PRECTOTCORR,T2M_MIN`, ignora a chave que termina em `13` (média anual) e troca `-999` por ausente; `baixar_ponto` tem os parâmetros fixos no código e o `03` não pode mudar.
- **Decisão**: `clima_bahia.baixar_ponto_power(...)` com os mesmos parâmetros e o mesmo tratamento, acrescida de `T2M_MAX`; a separação da resposta JSON em tabela fica em função pura (`power_json_para_tabela`), testada com JSON de amostra. Período: `ANO_COLETA_INICIO` (2015) até o último mês disponível. Saída `dados/brutos/clima_pontos_bahia.csv` com `ponto, mes, chuva_mm_dia, temp_min_c, temp_max_c`.
- **Mesma célula**: o `18` compara as séries de chuva dos 3 pontos par a par e imprime quais são idênticas (DOM_BASILIO e BRUMADO distam cerca de 48 km).
- **Alternativas**: importar `03_coletar_clima.baixar_ponto` (não permite `T2M_MAX` sem mudar o `03`).

## D5. INMET

- **Decisão**: baixar os ZIPs anuais 2015 a 2026 de `https://portal.inmet.gov.br/dadoshistoricos` para uma pasta de cache **fora** do repositório (`config.PASTA_CACHE_INMET`, ao lado da raiz), registrar o SHA-256 de cada ZIP, extrair só os CSV das estações A433, A430 (e A425 opcional) para `dados/brutos/inmet/`. A ordem de leitura do `--offline` está mais abaixo (adendo 3.7e).
- **Leitura**: metadados no topo (a parte de cabeçalho varia), separador `;`, decimal `,`, `latin-1`, `-9999` como ausente, `;` no fim da linha em alguns anos, colunas de data e hora em formatos diferentes (por exemplo `AAAA/MM/DD` e `AAAA-MM-DD`; hora `0000` e `0000 UTC`). O leitor localiza as colunas por nome normalizado, sem posição fixa, e falha com mensagem clara se a coluna de chuva não existir.
- **Agregação**: UTC para UTC−3 antes de agrupar por dia; chuva do dia = soma das horas; mês válido só com pelo menos 80% das horas com registro de chuva (`config.MIN_HORAS_CHUVA`); chuva do mês = soma; mm/dia = soma dividida pelos dias do mês; máxima e mínima mensais = média das máximas e das mínimas diárias.
- **Completude**: `inmet_completude.csv` com % de meses válidos por estação e ano; estação com menos de 50% em 2015 a 2022 interrompe o trabalho (parada da seção 10).
- **Confirmar na primeira execução**: a URL exata do ZIP anual (uma consulta de cabeçalho HTTP feita durante o planejamento não obteve resposta) e o formato real de cada ano. Por isso os testes do leitor usam trechos reais copiados após o primeiro download.
- **Download manual (decisão do autor)**: se o download automático falhar, o autor baixa os ZIPs pelo portal e os coloca na pasta de cache (nome `AAAA.zip`). O script então usa o ZIP do cache em vez de baixar.
- **`--offline`** (adendo 3.7e): nunca usa a rede. Lê primeiro `dados/brutos/inmet/` (que está no snapshot) e, só se o CSV da estação faltar ali, extrai do ZIP que já está no cache. No snapshot novo (que inclui `dados/brutos/inmet/`, mas não o cache), a reprodução do SC-D09 passa só com o snapshot, sem o cache.
- **Fora do modelo**: meses depois de 2026-06 (download manual com janela de 6 meses) só servem ao painel.

## D6. Definições operacionais (aprovadas pelo autor e gravadas no pré-registro, seções 3.6 e 3.7)

Aprovadas em 2026-12-11 e gravadas em `docs/preregistro-faseD.md`, seção 3.6 (commit `f32e310`) e seção 3.7 (commit `884d5e1`), **antes de qualquer cálculo com o alvo**. O texto de 3.1 a 3.5 não foi alterado. O pacote de retorno cita os três commits do pré-registro (`2fcd674`, `f32e310` e `884d5e1`).

1. **`conab_meses_desde_divulgacao` e A4 da Conab**: meses de calendário entre o mês da `data_divulgacao` do levantamento usado e o mês da previsão, `(ano_t − ano_div) × 12 + (mês_t − mês_div)`. Dispara com mais de 6.
2. **A4 do clima**: meses de calendário entre o último mês com dado da Bahia e o mês da previsão. Dispara com mais de 2.
3. **Desvio padrão**: populacional (`ddof = 0`) no z do A5 e no z do drift (A1), como no script 16.
4. **Janela do A5**: os 3 últimos meses com dado da Bahia até o mês da previsão; o painel mostra quais meses são. Climatologia: a mesma janela de 3 meses de calendário em cada ano, só com janelas inteiras dentro de 2015-01 a 2022-12 (8 janelas; 7 quando a janela cruza a virada do ano). O z e a regra da estação seca (média climatológica menor que 0,5 mm/dia) são calculados **por ponto**, DOM_BASILIO e PIATA.
5. **A3**: a classe de cada modelo é a do `predict()` (limiar 0,5); os limiares 0,40 e 0,65 valem só para o estado.

**Confirmações do autor, gravadas na seção 3.7** (antes eram leituras do plano; nenhuma muda número do pré-registro):

- **3.7a. Janela do A5**: três meses de calendário consecutivos que terminam no último mês com dado do ponto, até o mês da previsão. Se faltar algum desses 3 meses, o A5 daquele ponto não é calculado e o painel avisa (nunca preenche).
- **3.7b. A4 do clima**: vale o mês mais antigo entre o último mês com dado de DOM_BASILIO e o de PIATA (o ponto mais atrasado).
- **3.7c. Fonte**: o clima da Bahia do A4 e do A5 vem do NASA POWER (`clima_pontos_bahia.csv`); o INMET serve só para a validação e para a aba de contexto. O `22` não lê `inmet_mensal.csv` para calcular alerta.
- **3.7d. Média de DOM_BASILIO e PIATA** (`chuva_anom_ba_*`): exige os dois pontos no mês (`skipna=False`); se um faltar, a média do mês fica ausente. Como os 4 pontos originais não têm mês com falta parcial, a função nova com `skipna=False` continua reproduzindo as 6 colunas originais a 1e-12 (o teste da D2 afirma isso).
- **3.7e. `--offline`**: nunca usa a rede; lê primeiro `dados/brutos/inmet/` (que está no snapshot) e, só se faltar, extrai dos ZIPs do cache. O SC-D09 tem de passar só com o snapshot, sem o cache.
- Cada janela de 3 meses é identificada pelo mês final; a média climatológica e o desvio da janela usam as 8 (ou 7) janelas inteiras de 2015 a 2022.

## D7. Reuso do `15` no `21`

- **Decisão**: o `21` importa `15_sensibilidade_robusta` por `importlib` e usa só `rodar_protocolo`, `metricas_teste`, `grades`, `hashes` e `conferir_com_fase_b`, nunca o `main()`; `verificar_gravacao` do `15` não serve (exige sufixo `_robusta`), então o `21` tem a sua verificação de gravação (só grava nomes `*_faseD.*`, `modelo_producao.*`, `politica_alertas_teste.csv`, `politica_alertas_teste_final.csv` e a figura 24). O `rodar_protocolo` já troca `config.FEATURES_MODELO` num `try/finally`; o `21` repete o cuidado ao redor das 4 variantes e imprime ao final `config.FEATURES_MODELO restaurada`.
- **Conjuntos**: as colunas de cada variante entram em `modelagem_treino.csv` e `modelagem_teste.csv` por `merge` em `mes` a partir de `dataset_mensal_faseD.csv` (`validate="one_to_one"`), mantendo as mesmas 72 e 33 linhas. Valor ausente nas variáveis de qualquer variante interrompe com pergunta ao autor.
- **Verificação prévia (SC-D02 e SC-D03)**: hashes dos 3 arquivos da Fase B antes e depois; R reproduzido contra `METRICAS_ESPERADAS_ROBUSTA` (1e-4) e, mais estrito, contra `sensibilidade_robusta.csv` (mesmo pipeline determinístico).
- **Regra de decisão**: `blocos.decidir(notas)` (função pura) implementa a seção 3.3; o `21` só imprime e grava o resultado. O RF de classificação é a métrica de decisão e usa a configuração já escolhida pelo desempate.

## D8. Modelo de produção e reprodução

- `modelo_producao.joblib` = `{"pipelines": {"rf_classificacao", "logistica"}, "variaveis": [...], "hiperparametros": {...}}`, na mesma pasta de `modelos_treinados_robusta.joblib`. `modelo_producao.json` com variáveis, hiperparâmetros, origem (variante escolhida e regra), `data_geracao` e SHA-256 dos dados de treino (do CSV do treino, só as colunas usadas, serialização fixa).
- **Reprodução**: `data_geracao` é o único campo do JSON que muda entre rodadas. O SC-D09 compara as tabelas e figuras novas e também `modelo_producao.joblib` (byte a byte); se o `joblib` não for estável, o motivo é explicado no pacote de retorno e o teste de produção continua comparando as previsões nos 33 meses do teste.
- **Fora do Git, com resumo versionado (decisão do autor, 2026-12-11)**: `modelo_producao.joblib` e `.json` ficam em `dados/`, fora do Git, como os modelos das Fases B e C; o snapshot e os scripts os reproduzem. O `21` completo grava também `relatorio/tabelas/modelo_producao_resumo_faseD.csv` (colunas `item`, `modelo`, `nome`, `valor`; variáveis, hiperparâmetros e metadados, sem `data_geracao`), versionado, e o painel lê só dele. A exceção ao padrão são as duas tabelas curadas da Conab, que não se regeneram.
- Se a produção ficar em R, as previsões do teste são idênticas às de `modelos_treinados_robusta.joblib` (conferência feita no `21` e no teste).
- **`politica_alertas_teste.csv` (desvio aprovado)**: gerado na US2 com o modelo de produção em R, registra o que o autor viu antes da decisão dos blocos e **não é regravado**. Se o modelo final não for R, o `21` grava `politica_alertas_teste_final.csv`; se for R, só confere que os dois arquivos são idênticos.

## D9. Painel só leitura

- O painel lê o resumo `modelo_producao_resumo_faseD.csv` (variáveis, hiperparâmetros e origem) e as demais tabelas de `relatorio/tabelas/`; nunca lê `modelo_producao.json`, o `joblib` nem `dados/brutos/`.
- O `22` grava, além das tabelas pedidas, `contexto_conab_AAAA-MM.csv` e `contexto_chuva_bahia_AAAA-MM.csv` para a aba de contexto (último levantamento com data e bienalidade; chuva dos últimos 12 meses contra o normal 2015 a 2022, com o z de 3 meses do A5).
- Verificação: `streamlit.testing.v1.AppTest` sem exceção e `curl http://localhost:8501/_stcore/health` devolvendo `ok`. Capturas 25 e 26 pelo autor.
- Textos fixos e proibição de linguagem de compra, venda ou estocagem: constantes em `config.py`, testadas (nenhuma tela contém as palavras de recomendação).

## D10. Testes

- `tests/test_conab_asof.py`: nenhum mês usa levantamento posterior; alterar um levantamento futuro não muda meses anteriores; validações de soma (±1,0) e de ordem das datas; levantamento no mesmo mês; mês antes do primeiro levantamento fica ausente.
- `tests/test_clima_bahia.py`: variáveis só usam dados até o mês (padrão `test_variavel_so_usa_dados_ate_o_mes`); `-999` e `-9999` viram ausentes; leitor do INMET com trechos reais de anos diferentes; equivalência da anomalia (D2, com a média dos 4 pontos por `skipna=False`); média de DOM_BASILIO e PIATA que exige os dois pontos (3.7d); janela do A5 terminando no último mês com dado do ponto (3.7a); atraso do clima pelo ponto mais atrasado (3.7b); regra dos 80% das horas.
- `tests/test_producao.py`: lista de variáveis do JSON bate com a decisão; se a produção for R, macro-F1 do teste 0,6330 e AUC-ROC 0,7391 (±1e-4); arquivos da Fase B não mudaram (3 hashes); `blocos.decidir` com notas sintéticas cobrindo cada ramo da regra.
- `tests/test_alertas.py`: cada regra, bordas 0,40 e 0,65, precedência (A1 e A3 forçam "sem indicação"), A4 e A5 não mudam o estado, A5 não se aplica na estação seca; z de produção com `ddof = 0` (3.6c); classes pelo `predict()` e não pelos limiares do estado (3.6e).
- `tests/test_conab_asof.py` também cobre a contagem de trocas de sinal da H5; `tests/test_blocos.py` cobre os ramos da regra 3.3, que as colunas auxiliares nunca entram em variante e que `decidir` só recebe notas de CV.
- `tests/test_robustez_scripts.py` (US8): `--offline` não usa a rede (FR-027), mensagens de erro sem caminho da máquina (FR-024) e arquivos em UTF-8 (FR-025). O procedimento "hash antes e depois da suíte" não é teste: é a T107, rodada à mão.
- Em todos: nada grava, move ou apaga em `dados/`; o que exige arquivo ausente ou alterado usa `tmp_path` e `monkeypatch`.

## D11. Ordem de execução e commits

Segue a seção 7 do prompt. Os itens 4 e 5 (modelo de produção e alertas) não dependem de dados novos e podem ser feitos primeiro, mas o `21` só grava o modelo de produção final depois da avaliação dos blocos; antes disso, a função `avaliar_alertas` e o esqueleto do JSON são os entregáveis.

Ordem real dos primeiros commits (registrada em `docs/registro-de-correcoes.md`): o pré-registro (`2fcd674`) entrou na `master` antes do commit da emenda da constituição (`2e3481f`), que o autor havia aprovado antes do pré-registro. O trabalho da Fase D segue na branch `003-fase-d-conab-clima-producao`. Adendos do pré-registro: `f32e310` (3.6) e `884d5e1` (3.7). `.gitignore` e `pdfplumber`: `4e1af2a` e `3c761de`. A T002 (commit dos documentos do plano e do `tasks.md`) precisa estar concluída antes do commit da US1, para não repetir a inversão 1→2; os commits seguintes usam caminhos explícitos (`git commit -- <caminhos>`), porque o `git add -f` das tabelas da Conab deixa arquivos em stage.

## Riscos

1. **Tabela da Conab**: a extração com `pdfplumber` pode falhar em alguns boletins antigos (PDF com tabela como imagem ou layout diferente); nesse caso, transcrição manual e conferência do autor. Linha sem `conferido = sim` bloqueia o `19`.
2. **Piatã (A430) em pane**: lacunas esperadas; abaixo de 50% de meses válidos em 2015 a 2022 o trabalho para.
3. **INMET**: formatos entre anos e URL do ZIP ainda não inspecionados na prática.
4. **Datas de divulgação** da Conab: erro de data cria vazamento; por isso o teste SC-D04 e a coluna `data_aproximada`.
5. **Teste de 33 linhas** (cerca de 3 janelas independentes): qualquer leitura é indicativa; as decisões usam só a validação cruzada.
