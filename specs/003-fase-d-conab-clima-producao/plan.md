# Implementation Plan: Fase D — Conab, clima do semiárido baiano, modelo de produção e alertas conservadores

**Branch**: `003-fase-d-conab-clima-producao` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/003-fase-d-conab-clima-producao/spec.md`; plano técnico da seção 6 de `docs/prompt_copilot_faseD.md`; pré-registro em `docs/preregistro-faseD.md` (commits `2fcd674`, `f32e310` e `884d5e1`).

## Summary

Sete scripts novos (`17` a `22`, mais o `23` opcional), quatro módulos auxiliares sem prefixo numérico (`src/alertas.py`, `src/conab_asof.py`, `src/clima_bahia.py` e `src/blocos.py`), acréscimos em `src/config.py`, ajustes em `app/painel.py` e no README, e quatro arquivos de teste novos. Mesmo estilo das Fases A a C: funções simples, sem classes, configuração só em `src/config.py`, execução com `python src/NN_nome.py` a partir da raiz, mesmo ambiente (`.venv`, Python 3.12.2, dependências já fixadas em `requirements-lock.txt`).

Fluxo de dados:

1. `17` valida e processa a tabela de levantamentos da Conab (baixa os PDFs e registra o SHA-256; `--extrair` usa o `pdfplumber`, aprovado, só para gerar um rascunho que o autor confere: linha só vale com `conferido = sim`).
2. `18` coleta o NASA POWER de DOM_BASILIO, PIATA e BRUMADO e processa o INMET (A433, A430, opcional A425).
3. `19` junta tudo em `dataset_mensal_faseD.csv`, cópia integral do dataset atual mais as colunas novas (regra "as-of" para a Conab).
4. `20` gera a análise exploratória (figuras 20 a 23 e as 4 tabelas).
5. `21` confere a Fase B, reproduz R, avalia R, R+C, R+B e R+C+B, aplica a regra de decisão e grava o modelo de produção.
6. `22` prevê o mês, calcula o drift e aplica a política de alertas.
7. O painel lê o JSON e as tabelas, sem treinar nada.

Nada do que existe é sobrescrito: o `21` reaproveita as funções do `15` (e, por ele, do `09`) por `importlib`, sem tocar nos scripts `01` a `16`.

## Technical Context

**Language/Version**: Python 3.12.2, no `.venv` existente

**Primary Dependencies**: as já instaladas e fixadas em `requirements-lock.txt` (pandas 3.0.6, numpy 2.5.3, matplotlib 3.11.2, scikit-learn 1.9.1, requests 2.34.2, openpyxl, joblib 1.6.0, altair 6.3.0, streamlit 1.67.0, scipy 1.18.1; pytest 9.2.0 só em `requirements-dev.txt`). **Uma dependência nova, aprovada pelo autor em 2026-12-11: `pdfplumber` 0.11.10** (mais `pdfminer.six`, `pypdfium2`, `cryptography`, `cffi` e `pycparser`), instalada com o lock como restrição, sem mudar nenhum pacote existente (`pillow` continua 12.3.0), e registrada em `requirements.txt` e `requirements-lock.txt` (commit `3c761de`). Nenhuma outra dependência nova

**Storage**: CSVs, JSON e `joblib` em `dados/` (fora do Git); PDFs da Conab em `dados/brutos/conab/pdf/`; CSVs do INMET em `dados/brutos/inmet/`; cache dos ZIPs do INMET fora do repositório (pasta configurada em `config.py`); tabelas em `relatorio/tabelas/`; figuras em `relatorio/figuras/`

**Testing**: `pytest` (`tests/`), mais as verificações dentro dos scripts e o roteiro do `quickstart.md`. Os 53 testes da Fase C não mudam. Os novos só leem os arquivos reais já gerados (sem gravar, mover ou apagar nada em `dados/`) e usam `tmp_path` e `monkeypatch` para tudo que precisa de arquivo ausente ou alterado

**Target Platform**: Windows, PowerShell, terminal do PyCharm

**Project Type**: scripts de análise em lote, mais um painel local de leitura

**Performance Goals**: cada script novo em menos de 1 minuto, exceto o `21` (as grades do `09` rodam 4 vezes, uma por variante, mais a verificação de R) e a coleta de rede dos `17` e `18`

**Constraints**: sem classes nem camadas extras; configuração só em `config.py`; `SEMENTE = 42`; execuções repetidas geram tabelas e figuras idênticas; nenhum arquivo da reprodução da Fase C pode mudar de hash; scripts `17` e `18` com `--offline`; mensagens de erro sem caminho da máquina; arquivos de texto em UTF-8

**Scale/Scope**: 72 linhas de treino, 33 de teste, 129 linhas no dataset (2016-01 a 2026-09); cerca de 45 levantamentos da Conab (safras 2015 a 2026); 3 pontos NASA POWER e 2 a 3 estações INMET; 4 variantes de modelo (R, R+C, R+B, R+C+B) × 4 modelos

## Constitution Check

*GATE: avaliado antes da pesquisa e reavaliado após o desenho. Constituição v1.3.0.*

| Princípio ou regra | Verificação | Resultado |
|---|---|---|
| I. Dados reais e reprodutibilidade | Só dados de fontes identificáveis (Conab, NASA POWER, INMET); valor inexistente fica ausente e é relatado; nenhuma estimativa; `SEMENTE = 42`; PDFs com SHA-256; saídas novas conferidas em duas rodadas (SC-D09) | Passa |
| II. Ausência de vazamento e regra "as-of" | `conab_*` usam só levantamento com `data_divulgacao` ≤ último dia do mês (função isolada e testada, SC-D04); `chuva_anom_ba_*` usam climatologia 2015 a 2022 e `shift` de 3 e 6 meses; INMET depois de 2026-06 nunca entra no modelo | Passa |
| III. Validação temporal e uso do teste | Mesma divisão e mesma validação cruzada da Fase B (funções do `09` por `15`); decisão só na nota agrupada de CV; teste relatado como "leitura não independente" e sem decidir; pré-registro commitado antes de qualquer resultado | Passa |
| III. Modelo de produção (v1.3.0) | A variante com robusta passa a produção mais os blocos aprovados pela regra; o modelo de 13 variáveis fica como referência; o painel e o pacote citam que a escolha é posterior ao teste e que a CV quase não confirmou o ganho | Passa |
| III. Análise de sensibilidade (v1.2.0) | A frase "MUST NOT substituir o modelo final" é superada pela exceção registrada na v1.3.0 para a Fase D; `modelos_treinados_robusta.joblib` e `sensibilidade_robusta.csv` ficam intactos | Passa (exceção da constituição) |
| IV. Simplicidade e configuração central | Funções simples, sem classes; valores novos só em `config.py` (acréscimos); módulos auxiliares pequenos e sem prefixo numérico apenas onde o teste precisa importar a função | Passa |
| V. SDD e mudanças controladas | Constituição emendada e pré-registro antes; commits Conventional Commits (seção 7 do prompt); cada correção em `docs/registro-de-correcoes.md` | Passa |
| Additional Constraints: dados | Fontes novas só por acréscimo; snapshot de 2026-11-28 continua a referência; snapshot novo ao fim, guardado pelo autor | Passa |
| Additional Constraints: dependências | `pdfplumber` aprovado pelo autor em 2026-12-11 e registrado no `requirements-lock.txt`; nenhuma outra dependência nova | Passa |
| Additional Constraints: implantação e atualização | Alertas da seção 3.4 como regra única em `src/alertas.py`; atualização (opcional) só por acréscimo | Passa |

Sem violações; Complexity Tracking não se aplica. Observações que não são violação, ambas resolvidas pelo autor em 2026-12-11:

1. O prompt diz "mesma função que gera `chuva_anom_l3`", mas no código atual a anomalia é calculada **dentro do `main()` do `06`**, sem função reutilizável, e o `06` não pode mudar. Resolução aprovada (D2): função nova em `src/clima_bahia.py`, com teste que a aplica aos 4 pontos originais e exige igualdade (máx. 1e-12) com `chuva_anom`, `tempmin_anom` e as defasagens `_l3` e `_l6` do `dataset_mensal.csv`, na mesma ordem de operações do `06`.
2. O pré-registro não definia alguns detalhes operacionais; foram gravados na seção 3.6 (commit `f32e310`) e, com as confirmações do autor, na seção 3.7 (commit `884d5e1`), antes de qualquer cálculo com o alvo (D6).

## Decisões deste plano (detalhes em `research.md`)

| # | Decisão | Situação |
|---|---|---|
| D1 | Módulos auxiliares `alertas.py`, `conab_asof.py`, `clima_bahia.py` e `blocos.py` (funções puras e testáveis); os scripts `17` a `23` ficam finos | — |
| D2 | Anomalia climática da Bahia como função nova com teste de equivalência contra o dataset atual | aprovada |
| D3 | `pdfplumber` extrai para um rascunho; só vale linha de `conab_levantamentos.csv` com `conferido = sim`; o script nunca preenche valor nem grava `sim`; `boletins.csv` e `conab_levantamentos.csv` versionados com `git add -f`, PDFs fora do Git | aprovada |
| D4 | NASA POWER da Bahia com função própria no `clima_bahia.py` (mesmos parâmetros e tratamento de −999 do `03`, mais `T2M_MAX`), testada com JSON de amostra | — |
| D5 | INMET: cache dos ZIPs fora do repositório (o autor coloca os ZIPs lá se o download falhar); leitor tolerante a variações de formato, testado com trechos reais de anos diferentes | URL e formato confirmados no primeiro download |
| D6 | Definições operacionais do pré-registro (A4 da Conab e do clima, `ddof=0`, janela do A5, A3, fonte NASA POWER, média com `skipna=False`, `--offline`) | aprovadas; gravadas em 3.6 e 3.7 |
| D7 | `21` reaproveita `15_sensibilidade_robusta` (`rodar_protocolo`, `metricas_teste`) por `importlib`; restaura `config` num `finally`; em duas etapas (`--somente-r` na US1, completo na US5); `politica_alertas_teste.csv` da US2 não é regravado (se o modelo final não for R, a T075 grava `politica_alertas_teste_final.csv`) | aprovada |
| D8 | `modelo_producao.json` tem `data_geracao`; é o único campo do JSON que pode diferir entre rodadas; SC-D09 compara tabelas, figuras e `modelo_producao.joblib` (se o `joblib` não for estável byte a byte, o motivo é explicado); o modelo fica fora do Git e o resumo versionado `modelo_producao_resumo_faseD.csv` (sem `data_geracao`) é o que o painel lê, também comparado no SC-D09 | aprovada |
| D9 | Tabelas extras do `22` para o painel (`contexto_conab_*`, `contexto_chuva_bahia_*`); o painel nunca lê `dados/brutos/` | — |
| D10 | Testes só leem os dados reais (como na Fase C) e nunca gravam neles; amostras do INMET vêm de trechos reais copiados para `tests/amostras/` | — |

## Project Structure

### Documentation (this feature)

```text
specs/003-fase-d-conab-clima-producao/
├── plan.md              # Este arquivo
├── research.md          # Decisões técnicas (Fase 0)
├── data-model.md        # Entidades, arquivos e colunas (Fase 1)
├── quickstart.md        # Roteiro de execução e validação (Fase 1)
├── contracts/
│   └── interfaces.md    # Linha de comando dos scripts, funções públicas dos módulos e áreas do painel
├── checklists/
│   └── requirements.md
└── tasks.md             # Gerado depois por /speckit-tasks
```

### Source Code (repository root)

```text
src/
├── config.py                      # só acréscimos (pontos, estações, limiares, constantes esperadas, caminhos)
├── alertas.py                     # novo: avaliar_alertas (política da seção 3.4)
├── conab_asof.py                  # novo: validações da tabela e variáveis "as-of"
├── clima_bahia.py                 # novo: anomalia, NASA POWER (parse), leitor e agregação do INMET, z da chuva de 3 meses
├── blocos.py                      # novo: variantes e regra de decisão dos blocos
├── 17_conab_levantamentos.py      # novo (--offline)
├── 18_clima_bahia.py              # novo (--offline)
├── 19_dataset_faseD.py            # novo
├── 20_eda_faseD.py                # novo
├── 21_avaliar_blocos.py           # novo
├── 22_prever_producao.py          # novo [AAAA-MM]
└── 23_atualizar_dados.py          # novo, opcional (US7)

app/
└── painel.py                      # lê modelo_producao_resumo_faseD.csv; abas Previsão, Métricas e variáveis, Drift, Contexto da família produtora, Limitações

tests/
├── test_conab_asof.py             # novo
├── test_clima_bahia.py            # novo
├── test_producao.py               # novo
├── test_alertas.py                # novo
├── test_blocos.py                 # novo (regra 3.3)
├── test_painel.py                 # novo (AppTest)
├── test_robustez_scripts.py       # novo (US8: sem rede, sem caminho da máquina, UTF-8)
└── amostras/                      # novo: trechos reais do INMET de anos diferentes (poucas linhas)

docs/
├── mapa-fontes-conab.md           # novo
├── hashes-faseC.txt               # já gravado (verificação de partida)
├── saidas-faseD/                  # saída completa de cada script, versionada com a história (o pacote copia daqui)
├── preregistro-faseD.md           # já commitado
└── pacote-de-retorno-faseD.md     # no fim

dados/brutos/                      # fora do Git
├── conab/{boletins.csv, conab_levantamentos.csv, pdf/}
├── inmet/                         # CSVs das estações
├── clima_pontos_bahia.csv
└── inmet_mensal.csv
```

**Structure Decision**: estrutura plana de scripts numerados da Fase A a C (Option 1 do template, sem subpacotes). Os quatro módulos auxiliares existem só porque o teste precisa importar funções puras; um script com prefixo numérico só pode ser importado por `importlib`, como o `15` faz com o `09`. Os scripts de etapa continuam executáveis por `python src/NN_nome.py`.

## Complexity Tracking

Sem violações da constituição; nada a justificar.
