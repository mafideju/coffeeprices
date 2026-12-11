# Quickstart: validar a Fase D

Roteiro para provar, depois da implementação, que a Fase D funciona de ponta a ponta. Execute da raiz do projeto, no `.venv`, com `PYTHONUTF8=1` para arquivos com acentos. Contratos em `contracts/interfaces.md` e arquivos em `data-model.md`.

## Pré-requisitos

- Fase C como está: 53 testes passando e `docs/hashes-faseC.txt` gravado (verificação de partida feita em 2026-12-11).
- Constituição v1.3.0 e `docs/preregistro-faseD.md` commitados antes de qualquer resultado com o alvo.
- `dados/brutos/conab/boletins.csv` e `conab_levantamentos.csv` montados e conferidos pelo autor (SC-D05); se o `pdfplumber` for aprovado, só depois de registrar no `requirements-lock.txt`.
- Nenhuma dependência nova instalada sem aprovação do autor.

## 1. Partida: nada da Fase C mudou

```powershell
python -m pytest -q
# 53 passam (mais os novos, quando existirem)
```

Comparar o SHA-256 dos 56 arquivos de `dados/` e `relatorio/` com `docs/hashes-faseC.txt` (mesma regra de listagem da verificação de partida). Esperado: 56 idênticos (SC-D01). Conferir também os 3 hashes da Fase B (SC-D02).

## 2. Coleta (com rede) e depois processamento (sem rede)

```powershell
python src/17_conab_levantamentos.py
python src/18_clima_bahia.py
python src/17_conab_levantamentos.py --offline
python src/18_clima_bahia.py --offline
```

Esperado: `conab_validacao.csv` sem falha (soma ≤ 1,0 mil sacas, datas em ordem, 100% conferido); `inmet_completude.csv` por estação e ano; nenhuma estação abaixo de 50% de meses válidos em 2015 a 2022 (se houver, parar e perguntar); registro de qual par de pontos do NASA POWER caiu na mesma célula.

## 3. Dataset, análise exploratória e avaliação dos blocos

```powershell
python src/19_dataset_faseD.py
python src/20_eda_faseD.py
python src/21_avaliar_blocos.py
```

Esperado:

- `19`: 129 linhas; colunas antigas idênticas às de `dataset_mensal.csv`; ausentes das colunas novas impressos.
- `20`: 4 tabelas e figuras 20 a 23.
- `21`: hashes da Fase B iguais antes e depois; R reproduz os números de partida (notas de CV 0,6453, 0,7498, 31,2784 e 34,6379; RF de teste macro-F1 0,6330 e AUC-ROC 0,7391) dentro de 1e-4 (SC-D03); notas das 4 variantes; decisão da regra 3.3 impressa e gravada (SC-D07); `config.FEATURES_MODELO restaurada: 13 variáveis`.

## 4. Previsão e alertas

```powershell
python src/22_prever_producao.py
python src/22_prever_producao.py 2026-09
```

Esperado: estado do mês e alertas; lado a lado, a previsão da Fase C (RF de 13 variáveis, probabilidade de alta 0,1638) e a de produção; tabelas `previsao_producao_`, `alertas_`, `monitoramento_drift_producao_` e as duas de contexto. O script nunca lê o teste.

## 5. Painel

```powershell
python -c "from streamlit.testing.v1 import AppTest; a = AppTest.from_file('app/painel.py', default_timeout=60).run(); print('excecoes:', len(a.exception))"
streamlit run app/painel.py
curl.exe http://localhost:8501/_stcore/health
```

Esperado: nenhuma exceção; `ok` no teste de saúde; as 5 abas; os 4 textos fixos; sem palavras de recomendação. Capturas `25_painel_previsao_producao.png` e `26_painel_contexto_familia.png` pelo autor.

## 6. Testes completos

```powershell
python -m pytest -v
```

Esperado: todos passam (os 53 da Fase C sem mudança mais os novos); total informado (SC-D08). Os novos não gravam nada em `dados/`.

## 7. Reprodução das saídas novas (SC-D09)

A partir do novo snapshot de `dados/brutos/`, sem baixar nada:

```powershell
python src/17_conab_levantamentos.py --offline
python src/18_clima_bahia.py --offline
python src/19_dataset_faseD.py
python src/20_eda_faseD.py
python src/21_avaliar_blocos.py
python src/22_prever_producao.py
```

Guardar o SHA-256 das tabelas e figuras novas, rodar tudo de novo e comparar. Esperado: byte a byte iguais (o campo `data_geracao` do `modelo_producao.json` é o único que pode diferir e fica fora da comparação).

## 8. Fechamento

- SC-D01 e SC-D02 de novo: os 56 arquivos da Fase C e os 3 da Fase B idênticos a `docs/hashes-faseC.txt`.
- Registro em `docs/registro-de-correcoes.md`, seção "Fase D" no README e `docs/pacote-de-retorno-faseD.md` (21 itens, com as 3 ressalvas no topo).
- Se qualquer hash da Fase C mudar, o R divergir mais de 1e-4 ou uma estação do INMET ficar abaixo de 50%: parar e perguntar ao autor (seção 10 do prompt).
