# Implementation Plan: Fase C — métricas completas, diagnóstico, robusta, implantação e testes

**Branch**: `002-fase-c-implantacao-robusta` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-fase-c-implantacao-robusta/spec.md`

## Summary

Cinco scripts novos (`12` a `16`), um painel Streamlit só de leitura (`app/painel.py`) e quatro arquivos de teste mais um `conftest.py` (`tests/`), no mesmo estilo das Fases A e B: funções simples, sem classes, configuração só em `src/config.py`, execução com `python src/NN_nome.py` a partir da raiz. Os modelos da Fase B não são retreinados com mudança de configuração: os scripts `12`, `14` e `16` só carregam `modelos_treinados.joblib`, e o `13` reajusta os modelos nas dobras da validação cruzada com a configuração já escolhida, sem mudá-la, e confere as notas com `validacao_cruzada.csv`. O `15` treina a variante com robusta com o protocolo do `09` reaproveitado (sem copiar o código) e grava em arquivo separado. Os scripts `05` e `06` mudam o mínimo para trazer o robusta, e o resultado é comparado com uma cópia de segurança do dataset. Antes de tudo, os scripts `06`, `08`, `09` e `10` são executados de novo e as métricas da Fase B são conferidas (RF-01).

## Technical Context

**Language/Version**: Python 3.12.2, no `.venv` existente

**Primary Dependencies**: já instaladas: pandas 3.0.6, numpy 2.5.3, matplotlib 3.11.2, scikit-learn 1.9.1, openpyxl 3.1.5, requests 2.34.2. Novas (constituição v1.2.0): `streamlit` (painel, entra em `requirements.txt`) e `pytest` (testes, em `requirements-dev.txt`). Compatibilidade verificada em 2026-11-28 com `pip install --dry-run streamlit pytest` e `pip check`: streamlit 1.67.0 e pytest 9.2.0 instalam sem alterar nenhum pacote existente (pandas, numpy, pillow e packaging já atendem às faixas exigidas) e `pip check` está limpo. Dependências indiretas do streamlit (altair, pyarrow, pydeck, protobuf, uvicorn e outras) vêm junto e aparecem só no `requirements-lock.txt`; a aprovação do `streamlit` pelo autor cobre essas dependências indiretas (registrado em `docs/registro-de-correcoes.md`). A instalação real é a primeira tarefa da implementação (T001).

**Storage**: CSVs e `joblib` em `dados/` (fora do Git); tabelas em `relatorio/tabelas/`; figuras em `relatorio/figuras/`

**Testing**: `pytest` (`tests/`), mais verificações dentro dos scripts e o roteiro de `quickstart.md`. Os testes leem os arquivos gerados pelo pipeline em `dados/` e `relatorio/` (que não vão para o Git): se faltarem, falham com mensagem no formato da decisão 7 (script exato a rodar, ou restaurar o snapshot de `dados/brutos/` no caso dos scripts 01 a 04)

**Target Platform**: Windows, PowerShell, terminal do PyCharm

**Project Type**: scripts de análise em lote, mais um painel local de leitura

**Performance Goals**: cada script novo em menos de 1 minuto; o `15` é o mais lento (grades do `09` rodadas duas vezes: base, para conferência, e com robusta)

**Constraints**: sem classes nem camadas extras; configuração só em `config.py`; `SEMENTE = 42`; execuções repetidas geram tabelas idênticas; sem recoleta de dados; modelos da Fase B nunca retreinados com mudança de configuração

**Scale/Scope**: 72 linhas de treino, 33 de teste, 8 modelos congelados mais 4 da variante com robusta (15 variáveis)

## Constitution Check

*GATE: avaliado antes da pesquisa e reavaliado após o desenho. Constituição v1.2.0.*

| Princípio | Verificação | Resultado |
|---|---|---|
| I. Dados reais e reprodutibilidade | Só os arquivos de `dados/brutos/`; a única leitura nova é a coluna "Coffee, Robusta" da planilha já baixada (conferida: existe, em $/kg, sem valores ausentes de 2015-01 a 2026-09); `SEMENTE = 42`; RF-01 confere a reprodução antes de qualquer script novo | Passa |
| II. Ausência de vazamento | `robusta_usd_kg_var3m/6m/12m` usam `pct_change` (só passado), como o arábica; o `16` usa só variáveis de passado e z-score com média e desvio do treino; os testes verificam ONI com defasagem mínima de 2 meses | Passa |
| III. Validação temporal, métricas complementares e uso do teste | `12`, `13` e `14` só leem o teste para métricas complementares, diagnóstico e análise de erros dos mesmos modelos congelados; nenhum deles grava modelo; a variante (`15`) usa o protocolo pré-registrado (mesma validação cruzada, grades, pesos, semente e tolerâncias) e escolhe hiperparâmetros só com o treino; o resultado dela é relatado como está e não substitui o modelo final nem as 13 variáveis; o RF é descrito como escolhido depois do teste, com a validação cruzada favorecendo a logística (0,7778 contra 0,5982, conferido em `validacao_cruzada.csv`) | Passa |
| IV. Simplicidade e configuração central | funções simples, sem classes; novos valores só em `config.py` (ver abaixo); os scripts novos não duplicam grades nem variáveis | Passa |
| V. SDD e mudanças controladas | mudanças em `05`/`06` e as novas variáveis da variante foram aprovadas pelo autor em 2026-11-28; correções vão para `docs/registro-de-correcoes.md`, um commit Conventional Commits por tarefa | Passa |
| Additional Constraints (dados e dependências) | sem recoleta; só `streamlit` (em `app/`) e `pytest` (em `requirements-dev.txt`) | Passa |

Sem violações; Complexity Tracking não se aplica. Reavaliação depois do desenho: sem mudança. Duas observações que não são violação, mas ficam registradas: (1) a frase da constituição "O teste MUST ser usado uma única vez, ao final, para decisões de modelagem" vale só para decisões; as leituras de `12`, `13`, `14` e `15` seguem o parágrafo "Uso do teste". (2) A variante com robusta lê o teste uma vez para relatar o resultado; nenhuma decisão sobre ela depende dele.

## Decisões registradas (autor, 2026-11-28)

1. `FEATURES_MODELO_ROBUSTA = FEATURES_MODELO + ["robusta_usd_kg_var6m", "robusta_usd_kg_var12m"]`, `LIMITE_DRIFT_Z = 3` e os valores esperados das métricas da Fase B ficam em `config.py`.
2. `05` passa a gravar também `robusta.csv`; `06` junta `robusta.csv` e cria `robusta_usd_kg_var3m/6m/12m`, sem mudar nada do que existia. O `dataset_mensal.csv` tem cópia de segurança antes, e as colunas antigas são comparadas depois.
3. Scripts novos e saídas, como no BLOCO 2: `12` (métricas completas, curvas ROC), `13` (diagnóstico), `14` (análise de erros), `15` (robusta: correlação e variante), `16` (previsão em lote e drift).
4. O script `11` (previsão ilustrativa de 2026-09) fica como está, e o autor aprova seu uso como demonstração da implantação. A frase sobre a aprovação em `docs/pacote-de-retorno-faseb.md` é corrigida com a data real (2026-11-28).
5. Capturas do painel (`17_painel_previsao.png`, `18_painel_metricas.png`, `19_painel_drift.png`, `19_painel_drift_close.png`) são tiradas pelo autor, depois de abrir o painel.

## Decisões técnicas deste plano (detalhes em `research.md`)

Aprovadas pelo autor em 2026-11-28, com as condições C1 a C4, que passam a ser requisitos das tarefas. Cada condição aparece uma vez, junto da decisão a que se refere.

1. **Reuso do `09` no `15`, sem editar o `09` (C1).** O `15` importa `09_treinar_modelos` com `importlib.import_module` e chama só as funções auxiliares (`mostrar_divisoes`, `notas_baselines`, `nota_configuracao`, `ajustar_modelo`, `criar_pipeline`, `escolher`), nunca o `main()`, porque é o `main()` que grava `validacao_cruzada.csv`, `hiperparametros_escolhidos.csv` e `modelos_treinados.joblib`. Como as funções leem `config.FEATURES_MODELO` na hora da chamada, o `15` troca temporariamente esse valor por `FEATURES_MODELO_ROBUSTA`, num `try/finally` que restaura a lista original mesmo em caso de erro. Antes da variante, repete o caminho com as 13 variáveis e exige que as notas coincidam com `validacao_cruzada.csv`; assim o protocolo idêntico é verificado, não presumido. Só grava arquivos com sufixo `_robusta` (verificado por uma função antes de cada gravação) e imprime o SHA-256 dos três arquivos da Fase B antes e depois da execução, terminando com erro se algum mudar.
2. **Notas complementares da validação cruzada (C2).** `validacao_cruzada.csv` guarda só macro-F1 e RMSE. Para o diagnóstico (acurácia, acurácia balanceada, MAE), o `13` refaz as previsões agrupadas da validação com as configurações já escolhidas (`hiperparametros_escolhidos.csv`), mesmas divisões, e exige que macro-F1 e RMSE refeitos coincidam com `validacao_cruzada.csv` (por exemplo 0,7778 na logística e 0,5982 no RF); se não coincidirem, para sem gravar nada. Reajustar os modelos nas dobras com a configuração já escolhida não é retreino com configuração nova.
3. **Conjunto da variante.** O `15` lê `modelagem_treino.csv` e `modelagem_teste.csv` e acrescenta as duas colunas do robusta de `dataset_mensal.csv` pela chave `mes`: as linhas são exatamente as mesmas da Fase B (72 e 33).
4. **Probabilidades.** O `12` grava `previsoes_teste_proba.csv` (classe prevista e probabilidade de alta de logística e RF); o `14` lê esse arquivo, então a ordem é `12` antes de `14`.
5. **Drift.** z-score com a média e o desvio (populacional) do próprio `StandardScaler` do pipeline, isto é, do treino de 72 linhas; sem ler o treino de novo.
6. **Painel.** Abas (Previsão, Métricas e variáveis, Drift, Limitações). Lê CSVs; usa o `joblib` só para mostrar os hiperparâmetros do RF final. Se faltar um arquivo, mostra qual script rodar em vez de falhar. Verificação automática de que abre sem erro com `streamlit.testing.v1.AppTest`, mais `streamlit run` e `curl` no endpoint de saúde.
7. **Testes e mensagens de arquivo ausente (C3).** `pytest.ini` com `pythonpath = src` e `testpaths = tests`. `tests/conftest.py` concentra o aviso de arquivo ausente: um dicionário arquivo → script e uma função única, sem caminho absoluto da máquina, com três formatos: (a) arquivos gerados pelos scripts 01 a 04: "`<arquivo>` não encontrado: restaure o snapshot de `dados/brutos/` (README, seção Reprodução). Recoletar com o script 0N traz meses novos e pode mudar os números do relatório."; (b) `arabica.csv` e `robusta.csv`: "`<arquivo>` não encontrado: rode o script 05 (lê a planilha local do Banco Mundial)."; (c) arquivos de `dados/processados/` e tabelas de `relatorio/tabelas/`: "`<arquivo>` não encontrado: rode o script NN." (sempre o script exato, por decisão do autor, não uma faixa). O `test_arquivos_ausentes.py` confere os três formatos com `tmp_path` e `monkeypatch`. Constantes esperadas e a tolerância (`TOLERANCIA_REPRODUCAO = 1e-4`) em `config.py`.
8. **Proteção dos dados (C4).** Nenhum passo, script ou teste do projeto move, renomeia ou apaga arquivos reais de `dados/`. `dados/` não está no Git; há cópia de segurança em `..\backup_dados_2026-11-28.zip` (2026-11-28, antes da implementação), e a recoleta (scripts 01 a 04) está proibida na Fase C porque traria meses novos.
9. **Constantes extras em `config.py`**, além das três pedidas, para não repetir valores nos scripts novos: `MODELO_FINAL = "rf_classificacao"`, `MODELO_COMPARACAO = "logistica"`, `AVISO_TESTE` (a mesma frase do `10`), `TOLERANCIA_REPRODUCAO` e `ACURACIA_E_F1_ESPERADOS`.
## Project Structure

### Documentation (this feature)

```text
specs/002-fase-c-implantacao-robusta/
├── plan.md              # Este arquivo
├── research.md          # Decisões técnicas (Fase 0)
├── data-model.md        # Entidades, arquivos e colunas (Fase 1)
├── quickstart.md        # Roteiro de execução e validação (Fase 1)
├── contracts/
│   └── interfaces.md    # Linha de comando do 16 e áreas do painel
├── checklists/
│   └── requirements.md
└── tasks.md             # Gerado depois por /speckit-tasks
```

### Source Code (repository root)

```text
src/
├── config.py                      # + FEATURES_MODELO_ROBUSTA, LIMITE_DRIFT_Z, valores esperados, MODELO_FINAL, AVISO_TESTE
├── 05_ler_arabica.py              # passa a gravar também dados/brutos/robusta.csv (mudança mínima)
├── 06_montar_dataset.py           # junta robusta.csv e cria robusta_usd_kg_var3m/6m/12m (mudança mínima)
├── 12_metricas_completas.py       # RF-02
├── 13_diagnostico_overfitting.py  # RF-03
├── 14_analise_erros.py            # RF-04
├── 15_sensibilidade_robusta.py    # RF-05 e RF-06
└── 16_prever_lote.py              # RF-07

app/
└── painel.py                      # RF-08

tests/
├── conftest.py                    # aviso de arquivo ausente (arquivo -> script a rodar)
├── test_divisao_temporal.py
├── test_sem_vazamento.py
├── test_reproducao_metricas.py
└── test_arquivos_ausentes.py      # confere a mensagem com tmp_path e monkeypatch (nunca toca em dados/ reais)

pytest.ini                         # pythonpath = src
requirements.txt                   # + streamlit
requirements-dev.txt               # -r requirements.txt + pytest
requirements-lock.txt              # pip freeze, ao final
LICENSE                            # MIT, Marcio Rodrigues, 2026
README.md                          # passo a passo de 01 a 16, seção Reprodução, painel e testes

dados/                             # fora do Git
├── brutos/robusta.csv
└── processados/
    ├── dataset_mensal_faseB_backup.csv   # cópia de segurança, antes do 06 mudar
    └── modelos_treinados_robusta.joblib

relatorio/tabelas/                 # metricas_classificacao_completas.csv, previsoes_teste_proba.csv,
                                   # diagnostico_treino_cv_teste.csv, erros_rf_classificacao.csv, erros_resumo.csv,
                                   # correlacao_arabica_robusta.csv, sensibilidade_robusta.csv,
                                   # previsao_lote_<AAAA-MM>.csv, monitoramento_drift_<AAAA-MM>.csv
relatorio/figuras/                 # 13_curvas_roc.png, 14_treino_cv_teste.png, 15_erros_rf_no_tempo.png,
                                   # 16_arabica_vs_robusta.png; 17, 18 e 19 (capturas do painel, pelo autor)

docs/
├── registro-de-correcoes.md       # + linhas desta fase
└── pacote-de-retorno-faseC.md     # ao final
```

**Structure Decision**: estrutura plana existente (`src/NN_nome.py`), sem pacotes, classes ou camadas. Os scripts se comunicam por arquivos, como nas Fases A e B. `app/` e `tests/` são pastas novas, previstas pela constituição v1.2.0 e pelo spec.

## Fluxo

**Ordem de execução (e de implementação)**

1. RF-01: com os scripts `06`, `08`, `09` e `10` ainda sem alteração, guardar o hash das tabelas e dos CSVs de `dados/processados/`, rodar os quatro de novo e conferir hashes e métricas esperadas. Com a árvore limpa (depois dos três commits de documentação), `git status --short relatorio` também tem de ficar vazio para as tabelas versionadas. Qualquer diferença: parar e mostrar ao autor. Antes de mexer no `06`, copiar `dataset_mensal.csv` para `dataset_mensal_faseB_backup.csv`.
2. Instalar `streamlit` e `pytest` e criar `requirements-dev.txt` (T001). As constantes de `config.py` e o `pytest.ini` entram na tarefa que primeiro os usa (T003, T004, T008 e T010), para que a reprodução do passo 1 não altere nenhum arquivo.
3. `05` e `06` (robusta); rodar de novo `05`, `06`, `08`, `09`, `10`; conferir: `arabica.csv` idêntico, colunas antigas do dataset idênticas à cópia, tabelas da Fase B com hash idêntico.
4. `12`, depois `13` e `14` (o `14` lê a saída do `12`); depois `15`; depois `16`; depois `app/painel.py`.
5. Testes, documentação, `requirements-lock.txt` e pacote de retorno. Capturas do painel pelo autor (parada obrigatória).

**12_metricas_completas.py** (lê o teste só para métricas complementares)
1. Carrega modelos e baselines; prevê o teste (`predict` e `predict_proba` para logística e RF; baselines como no `10`).
2. Por modelo: acurácia, precisão, recall e F1 por classe (alta = 1, queda = 0), macro-F1, acurácia balanceada, VN, FP, FN, VP e AUC-ROC (baselines: `n/d`). Confere macro-F1 e matriz com `metricas_classificacao.csv` do `10`, e acurácia e F1 da alta com `ACURACIA_E_F1_ESPERADOS` (tolerância 1e-4); para se divergir.
3. Grava `metricas_classificacao_completas.csv`, `previsoes_teste_proba.csv` e `13_curvas_roc.png` (logística e RF, com a diagonal de referência e o aviso do teste). Imprime a ressalva: "A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda."

**13_diagnostico_overfitting.py**
1. Treino: modelos finais aplicados às mesmas 72 linhas. Teste: previsões do teste com os mesmos modelos. Validação cruzada: previsões agrupadas refeitas com as configurações escolhidas (decisão técnica 2); antes de gravar qualquer coisa, confere macro-F1 e RMSE refeitos contra `validacao_cruzada.csv` (0,7778 na logística, 0,5982 no RF, e os demais) e para se algum divergir (condição C2).
2. Tabela longa `diagnostico_treino_cv_teste.csv` (20 linhas: 4 modelos × 3 métricas e 4 modelos × 2 métricas), com `diferenca_treino_menos_teste` e a coluna `melhor` ("maior" ou "menor") para interpretar o sinal.
3. Figura `14_treino_cv_teste.png`: barras agrupadas de macro-F1 (classificação) e RMSE (regressão) nas três etapas.

**14_analise_erros.py**
1. Lê `previsoes_teste_proba.csv`; classifica cada mês em VP, VN, FP ou FN.
2. Grava `erros_rf_classificacao.csv` (33 linhas) e `erros_resumo.csv` (por ano e por tipo de erro, RF e logística).
3. Figura `15_erros_rf_no_tempo.png`: série real de `alvo_acum_12m` com os meses marcados como acerto, FP e FN.

**15_sensibilidade_robusta.py**
1. Lê `dataset_mensal.csv`; correlação arábica e robusta (níveis, `var6m`, `var12m`), no treino (2016-01 a 2021-12) e em todo o período: `correlacao_arabica_robusta.csv`; figura `16_arabica_vs_robusta.png` (as duas séries em base 100 em 2016-01).
2. Monta treino e teste da variante (decisão técnica 3); confere 72 e 33 linhas, sem NaN nas 15 variáveis.
3. Confere o protocolo (decisão técnica 1), treina a variante, avalia no teste e grava `modelos_treinados_robusta.joblib` e `sensibilidade_robusta.csv` (base contra com robusta, lado a lado, para os 4 modelos). Só grava arquivos com sufixo `_robusta`.
4. Imprime o resultado como está, sem juízo de valor, e a lembrança de que o modelo final continua o RF com as 13 variáveis.
5. Imprime o SHA-256 de `validacao_cruzada.csv`, `hiperparametros_escolhidos.csv` e `modelos_treinados.joblib`, medido antes e depois, e confirma que são idênticos (erro se não forem).

**16_prever_lote.py** (`python src/16_prever_lote.py [AAAA-MM]`)
1. Sem argumento: último mês de `dataset_mensal.csv` com as 13 variáveis completas. Com um mês sem as 13 variáveis: sai com mensagem, sem inventar valores.
2. Previsão do RF final (classe e probabilidade de alta) e da logística, marcadas como indicativas, com a janela prevista (t+1 a t+12). Se o mês já tem alvo conhecido, o script avisa.
3. Drift: z-score de cada variável; alerta quando |z| > `LIMITE_DRIFT_Z`. Grava `previsao_lote_<AAAA-MM>.csv` e `monitoramento_drift_<AAAA-MM>.csv`.

**app/painel.py**: ver `contracts/interfaces.md`.

**tests/**: `test_divisao_temporal.py` (72 e 33 linhas, intervalo de 12 meses, nenhuma data em comum, alvo do treino não alcança o teste); `test_sem_vazamento.py` (ONI com defasagem mínima de 2 meses em `FEATURES_MODELO` e `FEATURES_MODELO_ROBUSTA`, valores do dataset conferidos contra os arquivos brutos, alvos fora das variáveis); `test_reproducao_metricas.py` (métricas da Fase B refeitas dos modelos congelados e as do `12`, tolerância de 1e-4); `test_arquivos_ausentes.py` (os três formatos de mensagem, com `tmp_path` e `monkeypatch`, sem tocar em `dados/` reais); `conftest.py` (mapeamento arquivo → script e função da mensagem).
