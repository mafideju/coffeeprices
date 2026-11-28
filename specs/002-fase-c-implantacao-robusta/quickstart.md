# Roteiro de execução e validação (Fase C)

## Pré-requisitos

- Fases A e B concluídas: `dados/processados/dataset_mensal.csv` (129 linhas, 49 colunas antes da Fase C), `modelagem_treino.csv`, `modelagem_teste.csv`, `modelos_treinados.joblib` e as tabelas da Fase B.
- `.venv` ativo, execução sempre a partir da raiz do projeto.
- Cópia de segurança da pasta `dados/` feita em 2026-11-28, fora do projeto: `..\backup_dados_2026-11-28.zip` (11 arquivos), com `Compress-Archive -Path dados -DestinationPath ..\backup_dados_2026-11-28.zip`. `dados/` não está no Git: se um arquivo for perdido, a única recuperação seria recoletar, o que traria meses novos e mudaria todos os números do relatório.
- Definição: **snapshot de dados: cópia da pasta `dados/brutos/` de 2026-11-28, guardada pelo autor fora do repositório**. Os passos que falam em "snapshot" (mensagens de arquivo ausente, Passo 5 e README) se referem a essa cópia.
- Regra: nenhum passo deste roteiro, nenhum teste e nenhum script move, renomeia ou apaga arquivos reais de `dados/`. Os scripts só regravam as próprias saídas (por exemplo, o `06` regrava `dataset_mensal.csv`), e o teste da mensagem de arquivo ausente usa uma pasta temporária.
- Antes de instalar, a compatibilidade já foi verificada (`pip install --dry-run streamlit pytest` e `pip check`: sem conflito). Instalação: `pip install streamlit pytest` e depois `pip install -r requirements-dev.txt`; `pip check` deve continuar limpo.

## Passo 0: reprodutibilidade da Fase B (RF-01), antes de qualquer script novo

Com `05`/`06` ainda sem alteração, guardar o SHA-256 das tabelas de `relatorio/tabelas/` e dos CSVs de `dados/processados/`, e rodar:

```powershell
python src/06_montar_dataset.py
python src/08_preparar_modelagem.py
python src/09_treinar_modelos.py
python src/10_avaliar_modelos.py
```

Esperado no teste (tolerância 1e-4; a Fase B já deu hash idêntico):

| Modelo | macro-F1 | acurácia balanceada |
|---|---|---|
| baseline_maioria | 0,4107 | 0,5000 |
| baseline_persistencia_sinal | 0,2993 | 0,2891 |
| logistica | 0,4995 | 0,5043 |
| rf_classificacao | 0,5227 | 0,5261 |

| Modelo | RMSE |
|---|---|
| baseline_media | 35,0413 |
| baseline_persistencia | 55,8725 |
| ridge | 37,9301 |
| rf_regressao | 38,4511 |

Qualquer diferença: parar e mostrar ao autor. Depois, copiar `dataset_mensal.csv` para `dataset_mensal_faseB_backup.csv`.

Prova pelo Git (as tabelas de `relatorio/tabelas/` são versionadas): com a árvore limpa no início (depois dos três commits de documentação), rodar `git status --short relatorio`. Nenhuma tabela pode aparecer; se aparecer, a reprodução não foi exata: parar. Se aparecer figura (`.png`), abrir e comparar visualmente com a anterior; diferença só interna, sem mudança visível, não é problema.

## Passo 1: robusta nos dados (05 e 06)

```powershell
python src/05_ler_arabica.py
python src/06_montar_dataset.py
python src/08_preparar_modelagem.py
python src/09_treinar_modelos.py
python src/10_avaliar_modelos.py
```

Verificações: `dados/brutos/arabica.csv` com hash igual ao anterior; `robusta.csv` criado (141 meses, 2015-01 a 2026-09); dataset com 129 linhas e 53 colunas; as 49 colunas antigas iguais às da cópia de segurança; `modelagem_*.csv` e as tabelas da Fase B com hash igual ao do Passo 0; `git status --short relatorio` sem nenhuma tabela da Fase B listada (as tabelas novas só aparecem a partir do Passo 2).

## Passo 2: scripts novos

```powershell
python src/12_metricas_completas.py
python src/13_diagnostico_overfitting.py
python src/14_analise_erros.py
python src/15_sensibilidade_robusta.py
python src/16_prever_lote.py
```

| Script | Verificações esperadas |
|---|---|
| 12 | acurácia 0,6970 / 0,3636 / 0,5455 / 0,5758; F1 da alta 0,8214 / 0,5116 / 0,6512 / 0,6818; AUC-ROC só para logística e RF (`n/d` nos baselines); `13_curvas_roc.png`; impressão da ressalva "A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre prevê alta tem acurácia 0,6970 e não acerta nenhuma queda." |
| 13 | 20 linhas (8 modelos); `diferenca_treino_menos_teste` preenchida; macro-F1 e RMSE da validação cruzada refeitos iguais a `validacao_cruzada.csv` (logística 0,7778, RF 0,5982; o script para se algum divergir); `14_treino_cv_teste.png` |
| 14 | 33 meses; VP + VN + FP + FN = 33 para RF e logística; contagens do RF iguais à matriz da Fase B (VN 4, FP 6, FN 8, VP 15); resumo por 2023, 2024 e 2025; `15_erros_rf_no_tempo.png` |
| 15 | notas da validação cruzada com as 13 variáveis iguais a `validacao_cruzada.csv`; 72 e 33 linhas sem NaN; correlações no treino e em todo o período; tabela base contra com robusta; `modelos_treinados_robusta.joblib`; `16_arabica_vs_robusta.png`; resultado relatado como está; impressão do SHA-256 de `validacao_cruzada.csv`, `hiperparametros_escolhidos.csv` e `modelos_treinados.joblib` antes e depois, idênticos; só arquivos com sufixo `_robusta` gravados |
| 16 | sem argumento: mês 2026-09 (o último com as 13 variáveis), RF e logística iguais ao `11` (ambos preveem queda), rótulo "indicativa", z-scores e lista de alertas; `python src/16_prever_lote.py 2026-10` deve parar com mensagem (variáveis ausentes) |

## Passo 3: painel

```powershell
streamlit run app/painel.py
```

Abre sem erro, mostra as quatro abas. Verificação automatizada (sem navegador):

```powershell
python -c "from streamlit.testing.v1 import AppTest; at = AppTest.from_file('app/painel.py', default_timeout=60).run(); print('excecoes:', len(at.exception))"
```

Esperado: `excecoes: 0`. Depois, o autor tira as capturas `17_painel_previsao.png`, `18_painel_metricas.png`, `19_painel_drift.png` e `19_painel_drift_close.png` (detalhe das 13 linhas da tabela de drift) em `relatorio/figuras/`.

## Passo 4: testes

```powershell
python -m pytest
```

Esperado: todos passam (divisão temporal, ausência de vazamento, reprodução das métricas com tolerância 1e-4, mensagens de arquivo ausente). Se faltar algum arquivo de `dados/` ou `relatorio/`, o teste falha dizendo o que fazer, em três formatos: para os arquivos dos scripts 01 a 04, "`<arquivo>` não encontrado: restaure o snapshot de `dados/brutos/` (README, seção Reprodução). Recoletar com o script 0N traz meses novos e pode mudar os números do relatório."; para `arabica.csv` e `robusta.csv`, "`<arquivo>` não encontrado: rode o script 05 (lê a planilha local do Banco Mundial)."; para `dados/processados/`, "`<arquivo>` não encontrado: rode o script NN." Os três formatos são conferidos por `tests/test_arquivos_ausentes.py`, que aponta `config.DADOS_BRUTOS` e `config.DADOS_PROCESSADOS` para uma pasta temporária vazia (`tmp_path` com `monkeypatch`) e checa o texto; não há passo manual que mova arquivos reais.

## Passo 5: reprodutibilidade das saídas novas

Rodar os scripts `12` a `16` uma segunda vez e comparar o SHA-256 das tabelas novas (devem ser idênticos). Os PNG e o `.joblib` não entram na comparação. Para o SC-011, com as tabelas da Fase C já commitadas e a árvore limpa, rodar os scripts 05 a 16 a partir do snapshot preservado de `dados/brutos/` e conferir `git status --short relatorio` vazio (figuras `.png` seguem a regra de comparação visual do Passo 0).

## Passo 6: documentação

`README.md` com os passos 1 a 16, a seção "Reprodução" (snapshot preservado de `dados/brutos/`, scripts 05 em diante: números idênticos, prova com `git status --short relatorio` vazio; recoleta pelos scripts 01 a 04: mesmo método, números que podem diferir), o painel e os testes; `LICENSE` (MIT, Marcio Rodrigues, 2026); `requirements-dev.txt`; `requirements-lock.txt` (`pip freeze`, com as dependências indiretas do streamlit); `docs/pacote-de-retorno-faseC.md`; novas linhas em `docs/registro-de-correcoes.md`.
