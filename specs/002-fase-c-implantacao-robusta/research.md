# Pesquisa e decisões técnicas (Fase 0)

Sem `[NEEDS CLARIFICATION]` pendente. Cada decisão abaixo tem alternativas descartadas.

## 1. Compatibilidade de `streamlit` e `pytest` com o `.venv`

- **Decisão**: instalar `streamlit` (em `requirements.txt`) e `pytest` (em `requirements-dev.txt`, com `-r requirements.txt`).
- **Verificação (2026-11-28)**: `pip install --dry-run streamlit pytest` no `.venv` (Python 3.12.2) resolveu para streamlit 1.67.0 e pytest 9.2.0, mais dependências indiretas novas (altair 6.3.0, pyarrow 26.0.1, pydeck, protobuf, starlette, uvicorn, watchdog, websockets, jinja2, jsonschema, colorama, pluggy, iniconfig e outras). Nenhum pacote instalado foi alterado ou rebaixado (pandas 3.0.6, numpy 2.5.3, pillow 12.3.0 e packaging 26.3 já atendem). `pip check` do ambiente atual: "No broken requirements found". Conflito: nenhum, então não há motivo para parar.
- **Racional**: a constituição v1.2.0 permite exatamente essas duas dependências diretas. A aprovação do `streamlit` pelo autor cobre as dependências indiretas dele, listadas no `requirements-lock.txt` e registradas em `docs/registro-de-correcoes.md`.
- **Alternativas**: Panel, Dash ou Gradio (descartadas: fora da constituição); notebook em vez de painel (descartada: pedido explícito de `streamlit run`).

## 2. Como o `15` reaproveita o protocolo do `09` sem editar o `09`

- **Decisão (condição C1 do autor)**: `importlib.import_module("09_treinar_modelos")` (nome com dígito não pode ser importado com `import`, mas funciona com `importlib`). O `15` chama só as funções auxiliares: `mostrar_divisoes`, `notas_baselines`, `nota_configuracao`, `ajustar_modelo`, `criar_pipeline` e `escolher`. Elas leem `config.FEATURES_MODELO` na hora da chamada, então o `15` troca esse valor por `FEATURES_MODELO_ROBUSTA` dentro de um `try/finally` que restaura a lista original mesmo se der erro. Nunca chama o `main()` do `09`, que grava `validacao_cruzada.csv`, `hiperparametros_escolhidos.csv` e `modelos_treinados.joblib`.
- **Gravação**: o `15` só grava `correlacao_arabica_robusta.csv`, `sensibilidade_robusta.csv`, `modelos_treinados_robusta.joblib` e `16_arabica_vs_robusta.png`; uma função confere que o nome do destino termina em `_robusta` antes de cada gravação.
- **Prova de que a Fase B não foi tocada**: o `15` calcula o SHA-256 dos três arquivos da Fase B acima antes e depois da execução, imprime os seis valores e termina com erro se algum for diferente.
- **Garantia do protocolo**: antes da variante, o `15` roda o mesmo caminho com as 13 variáveis e compara as notas com `validacao_cruzada.csv` (igualdade até 1e-12). Se divergir, para: o protocolo reaproveitado não seria o da Fase B.
- **Racional**: o autor só autorizou mudanças mínimas em `05` e `06`; copiar ~60 linhas do `09` criaria uma segunda definição do protocolo que poderia divergir.
- **Alternativas**: (a) copiar as funções para o `15` (descartada: duplicação e risco de divergência, embora seja mais fácil de ler); (b) parametrizar o `09` com a lista de variáveis (descartada: mexe num script congelado da Fase B); (c) mover as funções para um módulo comum (descartada: camada extra). Se o autor preferir (a), a conferência contra `validacao_cruzada.csv` continua valendo.

## 3. Notas complementares da validação cruzada (RF-03)

- **Problema**: `validacao_cruzada.csv` só traz macro-F1 (classificação) e RMSE (regressão); o diagnóstico pede também acurácia, acurácia balanceada e MAE na validação cruzada.
- **Decisão (condição C2 do autor)**: o `13` refaz as previsões agrupadas de validação (3 divisões, 36 linhas) com `criar_pipeline` do `09` e as configurações de `hiperparametros_escolhidos.csv` (lidas com `ast.literal_eval`), e compara macro-F1 e RMSE refeitos com `validacao_cruzada.csv` antes de gravar qualquer saída (por exemplo 0,7778 na logística e 0,5982 no RF; igualdade até 1e-12). Para os baselines, repete a lógica de `notas_baselines` guardando as previsões. Divergência em qualquer modelo: o script para, sem gravar nada.
- **Racional**: é recalcular a avaliação da configuração já escolhida, não escolher outra. As divisões são as mesmas (`TimeSeriesSplit` com `GAP_MESES`).
- **Alternativa**: limitar a coluna de validação cruzada a macro-F1 e RMSE e deixar as outras vazias (descartada: a spec pede as três métricas nas três etapas).

## 4. Conjunto de dados da variante com robusta

- **Decisão**: `modelagem_treino.csv` e `modelagem_teste.csv` (saída do `08`) mais as colunas `robusta_usd_kg_var6m` e `robusta_usd_kg_var12m` de `dataset_mensal.csv`, juntadas pela coluna `mes`. As linhas são exatamente as da Fase B; o script confere 72 e 33 linhas e ausência de NaN.
- **Racional**: garante a mesma divisão sem tocar no `08` e sem repetir a regra de divisão.
- **Alternativa**: reconstruir treino e teste no `15` (descartada: duplica a regra do `08`).

## 5. Robusta no `05` e no `06`

- **Dados verificados**: a planilha `CMO-Historical-Data-Monthly.xlsx` (atualizada em 2026-10-02), aba "Monthly Prices", tem a coluna "Coffee, Robusta" (unidade $/kg), sem valores ausentes de 2015-01 a 2026-09 (141 meses). Nada será baixado.
- **Decisão no `05`**: extrair a leitura em uma função que recebe o nome da coluna e o arquivo de saída, e chamá-la para "Coffee, Arabica" (`arabica.csv`, `arabica_usd_kg`) e "Coffee, Robusta" (`robusta.csv`, `robusta_usd_kg`). O `arabica.csv` tem de sair byte a byte igual (hash antes e depois).
- **Decisão no `06`**: acrescentar `robusta.csv` à lista de junções e `robusta_usd_kg` ao laço de variações de 3, 6 e 12 meses (`pct_change`). `LAGS` não muda (não há defasagens do robusta). O dataset passa de 49 para 53 colunas (`robusta_usd_kg` mais 3 variações), mantendo as 129 linhas. As colunas antigas são comparadas com `dataset_mensal_faseB_backup.csv` por nome, com igualdade exata.
- **Impacto verificado**: o `07` usa listas explícitas de colunas (`BASE`, `FEATURES_CANDIDATAS`) e o filtro de defasagens `_l<dígito>` (os nomes novos não têm); portanto as tabelas e figuras da Fase A não mudam. O `08` usa só as 13 variáveis pelo nome.

## 6. AUC-ROC e métricas por classe

- **Decisão**: `roc_auc_score` e `roc_curve` com `predict_proba(X)[:, 1]`; antes, conferir que `classes_ == [0, 1]` (o alvo é gravado como 0.0 e 1.0). Baselines recebem a string `n/d` na coluna `auc_roc`. Precisão, recall e F1 por classe com `precision_recall_fscore_support(labels=[0, 1], zero_division=0)`; o baseline da maioria tem precisão da queda igual a 0 por definição (nenhuma previsão de queda), e isso aparece em nota na tabela.
- **Alternativa**: deixar `NaN` onde a precisão é indefinida (descartada: `zero_division=0` já é a convenção usada pelo `10` para o F1).

## 7. Análise de erros

- **Decisão**: tipo VP (real alta, previsto alta), VN (queda, queda), FP (real queda, previsto alta), FN (real alta, previsto queda). O resumo traz, por ano e por tipo de erro, a contagem, a média e o máximo de `alvo_acum_12m` nos meses errados, e acrescenta o máximo em valor absoluto, porque nos FP a variação real é negativa e o "máximo" sozinho (o menos negativo) engana.
- **Entrada**: `previsoes_teste_proba.csv` (saída do `12`), que traz a classe prevista pelo `predict` (e não por corte de probabilidade), para coincidir com a matriz da Fase B mesmo em empate de 0,5.

## 8. Drift (RF-07)

- **Decisão**: `z = (valor - média_treino) / desvio_treino`, com a média e o desvio populacional (ddof=0) do `StandardScaler` do pipeline final, que foi ajustado nas 72 linhas do treino; alerta quando `abs(z) > LIMITE_DRIFT_Z (3)`. A tabela traz variável, valor, média, desvio, z e alerta.
- **Racional**: é a mesma padronização que o modelo enxerga; não depende de reler o treino.
- **Limitação a citar**: com 72 linhas de treino, a média e o desvio são instáveis; o controle é básico, não um teste estatístico.

## 9. Painel Streamlit

- **Decisão**: um único `app/painel.py`, que insere `src/` no `sys.path` para usar `config`, lê CSVs (`dataset_mensal.csv`, `previsao_lote_*.csv` e `monitoramento_drift_*.csv` do mês mais recente, `metricas_classificacao_completas.csv`, `importancia_variaveis.csv`) e carrega `modelos_treinados.joblib` apenas para exibir os hiperparâmetros do RF final. Abas: Previsão (séries e previsão do último mês), Métricas e variáveis (tabela completa, matriz do RF, importância), Drift, Limitações. Nada é treinado nem gravado.
- **Arquivo ausente**: `st.warning` com o nome do script a rodar e `st.stop()`.
- **Verificação**: `streamlit.testing.v1.AppTest.from_file("app/painel.py").run()` sem exceções, `streamlit run` em modo `--server.headless true` e `curl` em `/_stcore/health`. As capturas 17, 18 e 19 ficam com o autor.
- **Alternativa**: várias páginas (`pages/`) (descartada: complexidade sem ganho).

## 10. Testes

- **Decisão**: `pytest.ini` com `pythonpath = src` e `testpaths = tests`; fixtures leem `dados/processados/` e `relatorio/tabelas/`. Se um arquivo faltar, o teste falha (não pula, porque um "passou" sem arquivos não prova nada) com mensagem que diz o que fazer, sem caminho absoluto da máquina (condição C3 do autor), em três formatos: (a) arquivos gerados pelos scripts 01 a 04 (`ipca_cafe_moido.csv`, `cambio.csv`, `clima_regioes.csv`, `oni.csv`): "`<arquivo>` não encontrado: restaure o snapshot de `dados/brutos/` (README, seção Reprodução). Recoletar com o script 0N traz meses novos e pode mudar os números do relatório."; (b) `arabica.csv` e `robusta.csv`: "`<arquivo>` não encontrado: rode o script 05 (lê a planilha local do Banco Mundial)."; (c) arquivos de `dados/processados/` e tabelas de `relatorio/tabelas/`: "`<arquivo>` não encontrado: rode o script NN." O mapeamento arquivo → script fica em um dicionário em `tests/conftest.py`, com uma função única que os arquivos de teste usam: `ipca_cafe_moido.csv` → 01, `cambio.csv` → 02, `clima_regioes.csv` → 03, `oni.csv` → 04, `arabica.csv` e `robusta.csv` → 05; `dataset_mensal.csv` → 06; `modelagem_treino.csv` e `modelagem_teste.csv` → 08; `modelos_treinados.joblib`, `validacao_cruzada.csv` e `hiperparametros_escolhidos.csv` → 09; tabelas de métricas da Fase B → 10; tabelas do `12` → 12. Arquivo sem entrada no dicionário faz a função dizer "rode os scripts do README". A função resolve as pastas pelo `config` na hora da chamada (`config.DADOS_BRUTOS`, `config.DADOS_PROCESSADOS`, `config.TABELAS`), o que permite ao `tests/test_arquivos_ausentes.py` apontá-las para `tmp_path` com `monkeypatch.setattr` e conferir os três formatos sem tocar em nenhum arquivo real. A mensagem cita o script exato, não uma faixa, por decisão do autor; para 01 a 04, o texto manda restaurar o snapshot em vez de recoletar, porque `dados/` está fora do Git e a recoleta mudaria os números. Nenhum passo do projeto move, renomeia ou apaga arquivos reais de `dados/`.
- **Divisão temporal**: 72 e 33 linhas; datas (2016-01 a 2021-12 e 2023-01 a 2025-09); 12 meses descartados entre as duas partes; nenhuma data em comum; último mês coberto pelo alvo do treino (treino + 12 meses) anterior ao primeiro mês do teste.
- **Sem vazamento**: nomes (`oni_l<N>` com N ≥ 2; nenhuma variável com sufixo de futuro; alvos fora das variáveis) e valores (cada variável do modelo, em cada mês, recalculada só com dados até aquele mês a partir dos arquivos brutos: ONI deslocado, variações do câmbio, do arábica e do robusta, anomalias climáticas com a climatologia até `ANO_FIM_TREINO`, e `acum12_passado`).
- **Reprodução**: métricas da Fase B refeitas dos modelos congelados e do `modelagem_teste.csv`, comparadas com `METRICAS_ESPERADAS_FASE_B` e `ACURACIA_E_F1_ESPERADOS` (tolerância 1e-4); as tabelas do `10` e do `12` também são conferidas entre si.
- **Alternativa**: `pytest.skip` quando faltam os dados (descartada, ver acima).

## 11. Reprodutibilidade (RF-01) e cópia de segurança

- **Decisão**: antes de qualquer mudança, calcular SHA-256 das tabelas de `relatorio/tabelas/` e dos CSVs de `dados/processados/` (e de `arabica.csv`), rodar `06`, `08`, `09` e `10` e recalcular. Os arquivos `.joblib` não entram na comparação de hash (o formato pode variar entre execuções); eles são conferidos pelas previsões (`previsoes_teste.csv`) e pelas métricas. Valores esperados no teste: os da spec (User Story 1). A Fase B já tinha conferido 12 tabelas com hash idêntico em 2 rodadas, então a expectativa é de igualdade total.
- **Cópia de segurança**: `dados/processados/dataset_mensal_faseB_backup.csv` (fora do Git, como `dados/`).

## 12. Documentação e licença

- **Decisão**: README com a tabela de ordem 1 a 16, a seção "Reprodução" (snapshot preservado de `dados/brutos/`: números idênticos; recoleta pelos scripts 01 a 04: mesmo método, números que podem diferir, porque as fontes trazem meses novos e podem revisar valores), o painel (`streamlit run app/painel.py`) e os testes (`pytest`); `LICENSE` MIT (Marcio Rodrigues, 2026); `requirements-lock.txt` com `pip freeze` depois de instalar streamlit e pytest (inclui as dependências indiretas); `requirements-dev.txt`; `docs/pacote-de-retorno-faseC.md` no formato do `pacote-de-retorno-faseb.md`, com números copiados das saídas reais.
- **Correção da frase de aprovação**: em `docs/pacote-de-retorno-faseb.md`, o título da seção 5.7 ("Previsão ilustrativa para 2026-09 (T014, aprovada pelo autor)") passa a dizer que o uso como demonstração da implantação foi aprovado pelo autor em 2026-11-28. O script `11` não muda.
