# Pesquisa e decisões técnicas: Fase D

Cada decisão tem o que foi escolhido, o motivo e as alternativas descartadas. As decisões D2, D3 e D6 dependem de confirmação do autor antes de qualquer cálculo com o alvo.

## D1. Módulos auxiliares sem prefixo numérico

- **Decisão**: criar `src/alertas.py`, `src/conab_asof.py`, `src/clima_bahia.py` e `src/blocos.py` com funções puras (sem classes, sem leitura de arquivo dentro da lógica). Os scripts `17` a `23` leem e gravam arquivos e chamam essas funções.
- **Motivo**: os testes exigidos (regra "as-of", bordas de alerta, leitor do INMET, regra de decisão) precisam importar a função sem executar o script. O `pytest.ini` já tem `pythonpath = src`. Um arquivo `17_...py` só é importável por `importlib`, como o `15` faz com o `09`.
- **Alternativas**: pôr a lógica nos scripts numerados e testar por `importlib` (funciona, mas deixa o `import` dos testes frágil e mistura E/S com regra); criar um pacote com subpastas (excesso para o nível do projeto, contra o princípio IV).

## D2. Anomalia climática da Bahia: função nova com teste de equivalência

- **Fato verificado**: no `06_montar_dataset.py`, a anomalia é calculada inline no `main()`: média do mês no período `ano <= ANO_FIM_TREINO` (2022) sobre a série que começa em 2015, e a variável é `valor − média do mesmo mês`; as defasagens vêm de `shift(lag)`. Não existe função reutilizável, e o `06` não pode mudar (regra 3).
- **Decisão**: `clima_bahia.anomalia_mensal(serie_mensal, ano_fim_climatologia)` implementa a mesma conta, e `clima_bahia.defasar(serie, meses)` usa `shift`. Um teste aplica a função ao `clima_regioes.csv` real (só leitura) e exige igualdade com `chuva_anom` e `tempmin_anom` do `dataset_mensal.csv` (tolerância 1e-12). Assim "mesma função" fica provado, não presumido.
- **Variável de H8**: média simples de `chuva_mm_dia` de DOM_BASILIO e PIATA por mês, depois anomalia e `shift` de 3 e 6 meses. A cobertura 2015-01 em diante garante defasagem de 6 meses já em 2016-01.
- **Alternativas**: editar o `06` para extrair uma função (proibido); copiar a conta sem teste (permite divergência silenciosa).
- **Confirmar com o autor**: o prompt fala em "mesma função"; o plano entrega função nova provadamente equivalente.

## D3. Leitura dos PDFs da Conab sem dependência nova

- **Decisão**: sem `pdfplumber` por padrão. O `17` (a) lê `boletins.csv` montado pelo autor, (b) baixa os PDFs para `dados/brutos/conab/pdf/` e grava o SHA-256 (com `--offline`, só processa os que já estão na pasta), (c) valida `conab_levantamentos.csv` transcrito e conferido pelo autor, (d) grava `conab_validacao.csv`. O script nunca preenche valor.
- **Motivo**: regra 8 e constituição v1.3.0: dependência nova só com aprovação. Sem leitor de PDF, a extração das linhas BRASIL e BA de 3 tabelas por boletim (cerca de 45 boletins) é manual.
- **Pergunta ao autor (antes da coleta)**: aprovar o `pdfplumber` (entra no `requirements-lock.txt`) para extrair e depois conferir, ou manter a transcrição manual? A recomendação do plano é aprovar, porque reduz o risco de erro de digitação, mas o plano funciona nos dois casos. O plano B (série histórica) só com aprovação explícita.
- **Datas**: valem a data de divulgação pública, nunca a do rodapé do boletim; se só o mês for conhecido, último dia do mês e `data_aproximada = sim`.
- **Risco registrado**: `dados/` está no `.gitignore`, então `conab_levantamentos.csv` (curadoria manual) não tem histórico no Git; a proteção é o snapshot guardado pelo autor, como nas fases anteriores, mais o SHA-256 dos PDFs.

## D4. NASA POWER da Bahia

- **Fato verificado**: o `03` usa o endpoint `https://power.larc.nasa.gov/api/temporal/monthly/point`, `community=ag`, parâmetros `PRECTOTCORR,T2M_MIN`, ignora a chave que termina em `13` (média anual) e troca `-999` por ausente; `baixar_ponto` tem os parâmetros fixos no código e o `03` não pode mudar.
- **Decisão**: `clima_bahia.baixar_ponto_power(...)` com os mesmos parâmetros e o mesmo tratamento, acrescida de `T2M_MAX`; a separação da resposta JSON em tabela fica em função pura (`power_json_para_tabela`), testada com JSON de amostra. Período: `ANO_COLETA_INICIO` (2015) até o último mês disponível. Saída `dados/brutos/clima_pontos_bahia.csv` com `ponto, mes, chuva_mm_dia, temp_min_c, temp_max_c`.
- **Mesma célula**: o `18` compara as séries de chuva dos 3 pontos par a par e imprime quais são idênticas (DOM_BASILIO e BRUMADO distam cerca de 48 km).
- **Alternativas**: importar `03_coletar_clima.baixar_ponto` (não permite `T2M_MAX` sem mudar o `03`).

## D5. INMET

- **Decisão**: baixar os ZIPs anuais 2015 a 2026 de `https://portal.inmet.gov.br/dadoshistoricos` para uma pasta de cache **fora** do repositório (`config.PASTA_CACHE_INMET`, ao lado da raiz), registrar o SHA-256 de cada ZIP, extrair só os CSV das estações A433, A430 (e A425 opcional) para `dados/brutos/inmet/`. Com `--offline`, só lê `dados/brutos/inmet/`.
- **Leitura**: metadados no topo (a parte de cabeçalho varia), separador `;`, decimal `,`, `latin-1`, `-9999` como ausente, `;` no fim da linha em alguns anos, colunas de data e hora em formatos diferentes (por exemplo `AAAA/MM/DD` e `AAAA-MM-DD`; hora `0000` e `0000 UTC`). O leitor localiza as colunas por nome normalizado, sem posição fixa, e falha com mensagem clara se a coluna de chuva não existir.
- **Agregação**: UTC para UTC−3 antes de agrupar por dia; chuva do dia = soma das horas; mês válido só com pelo menos 80% das horas com registro de chuva (`config.MIN_HORAS_CHUVA`); chuva do mês = soma; mm/dia = soma dividida pelos dias do mês; máxima e mínima mensais = média das máximas e das mínimas diárias.
- **Completude**: `inmet_completude.csv` com % de meses válidos por estação e ano; estação com menos de 50% em 2015 a 2022 interrompe o trabalho (parada da seção 10).
- **Confirmar na primeira execução**: a URL exata do ZIP anual (uma consulta de cabeçalho HTTP feita durante o planejamento não obteve resposta) e o formato real de cada ano. Por isso os testes do leitor usam trechos reais copiados após o primeiro download.
- **Fora do modelo**: meses depois de 2026-06 (download manual com janela de 6 meses) só servem ao painel.

## D6. Definições que o pré-registro não fixa

O pré-registro é congelado. Estes detalhes são operacionais e ficam registrados aqui, **antes de qualquer cálculo com o alvo**. Autor confirma ou corrige.

1. **`conab_meses_desde_divulgacao`** (e o critério do A4 "mais de 6 meses"): diferença em meses de calendário entre o mês _t_ e o mês da `data_divulgacao` do levantamento usado, isto é, `(ano_t − ano_div) × 12 + (mês_t − mês_div)`. A4 dispara com valor > 6.
2. **Desvio padrão do z do A5**: populacional (`ddof = 0`), como no drift do script 16 (que usa o `StandardScaler`). A climatologia tem 8 valores (2015 a 2022).
3. **Janela do A5**: média dos 3 últimos meses de chuva NASA POWER que terminam no último mês com dado da Bahia ≤ mês da previsão, comparada com a mesma janela de calendário em 2015 a 2022 (a janela é identificada pelo mês final; janelas que cruzam o ano entram pelo ano do mês final). Defasagem entre esse mês e o mês da previsão é o que o A4 informa. A estação seca vale quando a média climatológica da janela é menor que 0,5 mm/dia.
4. **Classes para A3**: classe prevista pelo `predict` de cada pipeline (limiar 0,5 do modelo), não o estado da política.

## D7. Reuso do `15` no `21`

- **Decisão**: o `21` importa `15_sensibilidade_robusta` por `importlib` e usa só `rodar_protocolo`, `metricas_teste`, `grades`, `hashes` e `conferir_com_fase_b`, nunca o `main()`; `verificar_gravacao` do `15` não serve (exige sufixo `_robusta`), então o `21` tem a sua verificação de gravação (só grava nomes `*_faseD.*`, `modelo_producao.*` e a figura 24). O `rodar_protocolo` já troca `config.FEATURES_MODELO` num `try/finally`; o `21` repete o cuidado ao redor das 4 variantes e imprime ao final `config.FEATURES_MODELO restaurada`.
- **Conjuntos**: as colunas de cada variante entram em `modelagem_treino.csv` e `modelagem_teste.csv` por `merge` em `mes` a partir de `dataset_mensal_faseD.csv` (`validate="one_to_one"`), mantendo as mesmas 72 e 33 linhas. Valor ausente nas variáveis de qualquer variante interrompe com pergunta ao autor.
- **Verificação prévia (SC-D02 e SC-D03)**: hashes dos 3 arquivos da Fase B antes e depois; R reproduzido contra `METRICAS_ESPERADAS_ROBUSTA` (1e-4) e, mais estrito, contra `sensibilidade_robusta.csv` (mesmo pipeline determinístico).
- **Regra de decisão**: `blocos.decidir(notas)` (função pura) implementa a seção 3.3; o `21` só imprime e grava o resultado. O RF de classificação é a métrica de decisão e usa a configuração já escolhida pelo desempate.

## D8. Modelo de produção e reprodução

- `modelo_producao.joblib` = `{"pipelines": {"rf_classificacao", "logistica"}, "variaveis": [...], "hiperparametros": {...}}`, na mesma pasta de `modelos_treinados_robusta.joblib`. `modelo_producao.json` com variáveis, hiperparâmetros, origem (variante escolhida e regra), `data_geracao` e SHA-256 dos dados de treino (do CSV do treino, só as colunas usadas, serialização fixa).
- **Reprodução**: `data_geracao` é o único campo que muda entre rodadas; o SC-D09 compara as tabelas e figuras novas. O `joblib` não entra na comparação byte a byte, mas o teste de produção compara as previsões nos 33 meses do teste.
- Se a produção ficar em R, as previsões do teste são idênticas às de `modelos_treinados_robusta.joblib` (conferência feita no `21` e no teste).

## D9. Painel só leitura

- O painel lê `modelo_producao.json` (lista de variáveis), as tabelas de `relatorio/tabelas/` e o `joblib` só para hiperparâmetros. Nunca lê `dados/brutos/`.
- O `22` grava, além das tabelas pedidas, `contexto_conab_AAAA-MM.csv` e `contexto_chuva_bahia_AAAA-MM.csv` para a aba de contexto (último levantamento com data e bienalidade; chuva dos últimos 12 meses contra o normal 2015 a 2022, com o z de 3 meses do A5).
- Verificação: `streamlit.testing.v1.AppTest` sem exceção e `curl http://localhost:8501/_stcore/health` devolvendo `ok`. Capturas 25 e 26 pelo autor.
- Textos fixos e proibição de linguagem de compra, venda ou estocagem: constantes em `config.py`, testadas (nenhuma tela contém as palavras de recomendação).

## D10. Testes

- `tests/test_conab_asof.py`: nenhum mês usa levantamento posterior; alterar um levantamento futuro não muda meses anteriores; validações de soma (±1,0) e de ordem das datas; levantamento no mesmo mês; mês antes do primeiro levantamento fica ausente.
- `tests/test_clima_bahia.py`: variáveis só usam dados até o mês (padrão `test_variavel_so_usa_dados_ate_o_mes`); `-999` e `-9999` viram ausentes; leitor do INMET com trechos reais de anos diferentes; equivalência da anomalia (D2); regra dos 80% das horas.
- `tests/test_producao.py`: lista de variáveis do JSON bate com a decisão; se a produção for R, macro-F1 do teste 0,6330 e AUC-ROC 0,7391 (±1e-4); arquivos da Fase B não mudaram (3 hashes); `blocos.decidir` com notas sintéticas cobrindo cada ramo da regra.
- `tests/test_alertas.py`: cada regra, bordas 0,40 e 0,65, precedência (A1 e A3 forçam "sem indicação"), A4 e A5 não mudam o estado, A5 não se aplica na estação seca.
- Em todos: nada grava, move ou apaga em `dados/`; o que exige arquivo ausente ou alterado usa `tmp_path` e `monkeypatch`.

## D11. Ordem de execução e commits

Segue a seção 7 do prompt. Os itens 4 e 5 (modelo de produção e alertas) não dependem de dados novos e podem ser feitos primeiro, mas o `21` só grava o modelo de produção final depois da avaliação dos blocos; antes disso, a função `avaliar_alertas` e o esqueleto do JSON são os entregáveis.

Observação: pela ordem da seção 7, o commit da emenda da constituição (item 1) ainda está pendente no working tree.

## Riscos

1. **Tabela da Conab** (maior risco de prazo e de erro): dependente de transcrição manual ou de aprovação do `pdfplumber`.
2. **Piatã (A430) em pane**: lacunas esperadas; abaixo de 50% de meses válidos em 2015 a 2022 o trabalho para.
3. **INMET**: formatos entre anos e URL do ZIP ainda não inspecionados na prática.
4. **Datas de divulgação** da Conab: erro de data cria vazamento; por isso o teste SC-D04 e a coluna `data_aproximada`.
5. **Teste de 33 linhas** (cerca de 3 janelas independentes): qualquer leitura é indicativa; as decisões usam só a validação cruzada.
