# Quickstart: validar a Fase D

Roteiro para provar, depois da implementação, que a Fase D funciona de ponta a ponta. Execute da raiz do projeto, no `.venv`, com `PYTHONUTF8=1` para arquivos com acentos. Contratos em `contracts/interfaces.md` e arquivos em `data-model.md`.

## Pré-requisitos

- Fase C como está: 53 testes passando e `docs/hashes-faseC.txt` gravado (verificação de partida feita em 2026-12-11).
- Constituição v1.3.0 e `docs/preregistro-faseD.md` (seções 3.1 a 3.7; commits `2fcd674`, `f32e310` e `884d5e1`) commitados antes de qualquer resultado com o alvo.
- `dados/brutos/conab/boletins.csv` montado pelo autor e `conab_levantamentos.csv` conferido (SC-D05): só vale linha com `conferido = sim`; o `pdfplumber` (aprovado, commit `3c761de`) só gera o rascunho `conab_extraido.csv`.

## 1. Partida: nada da Fase C mudou

```powershell
python -m pytest -q
# 53 passam (mais os novos, quando existirem)
```

Comparar o SHA-256 dos 56 arquivos de `dados/` e `relatorio/` com `docs/hashes-faseC.txt` (mesma regra de listagem da verificação de partida: os caminhos são os do próprio arquivo). Esperado: 56 idênticos (SC-D01). Conferir também os 3 hashes da Fase B (SC-D02) e que os scripts `01` a `16` e o `src/config.py` não tiveram linha removida desde o ponto de partida. Este é o comando da VC (T004); sai com código 1 se algo falhar:

```python
import hashlib, pathlib, subprocess, sys

def sha(caminho):
    return hashlib.sha256(pathlib.Path(caminho).read_bytes()).hexdigest()

falhas = []
fase_c = [l.split("  ", 1) for l in pathlib.Path("docs/hashes-faseC.txt").read_text(encoding="utf-8").splitlines()]
falhas += [c for h, c in fase_c if sha(c) != h]
print(f"Fase C: {len(fase_c) - len(falhas)} de {len(fase_c)} idênticos")

fase_b = {
    "relatorio/tabelas/validacao_cruzada.csv": "eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582",
    "relatorio/tabelas/hiperparametros_escolhidos.csv": "4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88",
    "dados/processados/modelos_treinados.joblib": "36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44",
}
divergentes = [c for c, h in fase_b.items() if sha(c) != h]
falhas += divergentes
print(f"Fase B: {len(fase_b) - len(divergentes)} de {len(fase_b)} idênticos")

base = subprocess.run(["git", "merge-base", "HEAD", "master"], capture_output=True, text=True, check=True).stdout.strip()
scripts = sorted(str(p) for p in pathlib.Path("src").glob("[01][0-9]_*.py") if int(p.name[:2]) <= 16) + ["src/config.py"]
numstat = subprocess.run(["git", "diff", "--numstat", base, "--", *scripts], capture_output=True, text=True, check=True).stdout
removidas = [l for l in numstat.splitlines() if l.split("\t")[1] != "0"]
falhas += removidas
print(f"Scripts 01 a 16 e config.py: {len(removidas)} com linha removida desde {base[:7]}")
sys.exit(1 if falhas else 0)
```

## 2. Coleta (com rede) e depois processamento (sem rede)

```powershell
python src/17_conab_levantamentos.py
python src/17_conab_levantamentos.py --extrair
python src/18_clima_bahia.py
python src/17_conab_levantamentos.py --offline
python src/18_clima_bahia.py --offline
```

`--extrair` gera só o rascunho `conab_extraido.csv` (sempre `conferido = não`): o autor confere cada linha contra o PDF e grava `conab_levantamentos.csv` com `conferido = sim` antes do `--offline`. O `--offline` nunca usa a rede e lê `dados/brutos/inmet/` antes dos ZIPs do cache.

Esperado: `conab_validacao.csv` sem falha (soma ≤ 1,0 mil sacas, datas em ordem, 100% conferido); `inmet_completude.csv` por estação e ano; nenhuma estação abaixo de 50% de meses válidos em 2015 a 2022 (se houver, parar e perguntar); registro de qual par de pontos do NASA POWER caiu na mesma célula.

## 3. Dataset, análise exploratória e avaliação dos blocos

Toda execução de script grava a saída completa em `docs/saidas-faseD/` (UTF-8, versionada com a história): `cmd /c "set PYTHONUTF8=1&& .venv\Scripts\python.exe src\21_avaliar_blocos.py > docs\saidas-faseD\saida_21.txt 2>&1"`. O modelo de produção fica em `dados/` (fora do Git); o painel lê o resumo `relatorio/tabelas/modelo_producao_resumo_faseD.csv`.

```powershell
python src/19_dataset_faseD.py
python src/20_eda_faseD.py
python src/21_avaliar_blocos.py --somente-r   # US1 e US2: só R, modelo de produção e política de alertas
python src/21_avaliar_blocos.py               # US5: as 4 variantes e a decisão pela regra 3.3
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

Esperado: nenhuma exceção (o painel lista as variáveis e os hiperparâmetros a partir do resumo, sem abrir `modelo_producao.*`); `ok` no teste de saúde; as 5 abas; os 4 textos fixos; sem palavras de recomendação. Capturas `25_painel_previsao_producao.png` e `26_painel_contexto_familia.png` pelo autor.

## 6. Testes completos

```powershell
python -m pytest -v
```

Esperado: todos passam (os 53 da Fase C sem mudança mais os novos); total informado (SC-D08). Os novos não gravam nada em `dados/`: o procedimento é calcular o SHA-256 de todos os arquivos de `dados/` e `relatorio/tabelas/` **antes**, rodar `pytest -v` e calcular **depois**; as duas listas têm de ser iguais (T107; é um procedimento, não um teste da suíte).

## 7. Reprodução das saídas novas (SC-D09)

A partir do novo snapshot de `dados/brutos/` (restaurado num checkout limpo, **sem a pasta de cache dos ZIPs do INMET**), sem baixar nada e sem rede:

```powershell
python src/17_conab_levantamentos.py --offline
python src/18_clima_bahia.py --offline
python src/19_dataset_faseD.py
python src/20_eda_faseD.py
python src/21_avaliar_blocos.py
python src/22_prever_producao.py
```

Guardar o SHA-256 das tabelas e figuras novas (inclusive `modelo_producao_resumo_faseD.csv`), de `dataset_mensal_faseD.csv`, de `politica_alertas_teste.csv` (e `politica_alertas_teste_final.csv`, se existir) e de `modelo_producao.joblib`; rodar tudo de novo e comparar. Esperado: byte a byte iguais (no `modelo_producao.json`, só `data_geracao` pode diferir e fica fora da comparação; se o `joblib` não for estável, explicar o motivo).

## 8. Fechamento

- SC-D01 e SC-D02 de novo: os 56 arquivos da Fase C e os 3 da Fase B idênticos a `docs/hashes-faseC.txt`.
- Registro em `docs/registro-de-correcoes.md`, seção "Fase D" no README e `docs/pacote-de-retorno-faseD.md` (21 itens, com as 3 ressalvas no topo).
- Se qualquer hash da Fase C mudar, o R divergir mais de 1e-4 ou uma estação do INMET ficar abaixo de 50%: parar e perguntar ao autor (seção 10 do prompt).
