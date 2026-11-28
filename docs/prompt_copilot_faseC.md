# Fase C (relatório final: métricas completas, diagnóstico, erros, robusta e implantação) via Spec Kit: prompts para o Copilot

Como usar, na ordem, no chat do Copilot (modo agente) com o projeto `cafe-ml` aberto. Entre uma etapa e outra, leia o resultado e só então passe para a próxima. Nada de commit sem a sua aprovação; um commit por tarefa (Conventional Commits, tipo e descrição em inglês).

1. Cole o BLOCO 0 depois de `/speckit.constitution` (emenda da constituição para v1.2.0). Revise o diff antes de aceitar.
2. Cole o BLOCO 1 depois de `/speckit.specify` (cria a spec `002`).
3. Cole o BLOCO 2 depois de `/speckit.plan`.
4. Cole o BLOCO 3 depois de `/speckit.tasks` e revise a lista de tarefas.
5. Rode `/speckit.analyze` (se disponível) para conferir coerência entre constituição, spec, plano e tarefas.
6. Cole o BLOCO 4 depois de `/speckit.implement`.
7. Ao final, peça o pacote de retorno (BLOCO 5) e traga para o chat de metodologia.

---

## BLOCO 0: para `/speckit.constitution` (emenda v1.1.0 para v1.2.0, MINOR)

Emende a constituição, sem remover nada do que existe, com estas mudanças aprovadas pelo autor em 2026-11-28. Atualize o Sync Impact Report, a versão (1.2.0) e a data de emenda.

1. **Princípio III, métricas complementares.** Acrescente: "O modelo oficial do relatório final da disciplina exige acurácia, precisão, recall, F1 e AUC-ROC. Essas métricas MUST ser reportadas como complementares, junto com as métricas de decisão (macro-F1 e acurácia balanceada), sempre com a ressalva de que a acurácia simples engana no teste desbalanceado (70% de alta). Precisão, recall e F1 MUST ser informados por classe (alta e queda). AUC-ROC só para modelos que produzem probabilidade. As métricas complementares MUST NOT mudar nenhuma decisão de modelagem."
2. **Princípio III, uso do teste.** Acrescente: "Leituras adicionais do teste são permitidas apenas para calcular métricas complementares, diagnóstico de overfitting e análise de erros dos mesmos modelos congelados da Fase B. Retreinar, mudar variáveis, grades, pesos ou hiperparâmetros olhando o teste continua proibido."
3. **Princípio III, modelo final.** Acrescente: "Modelo final para implantação: Random Forest de classificação (`rf_classificacao`), escolhido pelo autor em 2026-11-28, depois da avaliação no teste. A escolha MUST ser descrita como posterior ao teste, com a informação de que a validação cruzada favoreceu a regressão logística (macro-F1 agrupado 0,7778 contra 0,5982)."
4. **Princípio III, análise de sensibilidade.** Acrescente: "Variante pré-registrada com o preço internacional do robusta (proxy do conilon): mesmas 13 variáveis mais `robusta_usd_kg_var6m` e `robusta_usd_kg_var12m`, mesmo protocolo (mesma validação cruzada, grades, pesos, semente e tolerâncias). O resultado MUST ser relatado como está e MUST NOT substituir o modelo final nem as 13 variáveis do modelo principal."
5. **Additional Constraints, dados.** Acrescente: "A Fase C MUST NOT recoletar dados das APIs: usa os arquivos já presentes em `dados/brutos/` (retrato até 2026-09), para manter os números comparáveis ao relatório parcial. A única leitura nova é a coluna 'Coffee, Robusta' da mesma planilha Pink Sheet já baixada."
6. **Additional Constraints, dependências.** Acrescente: "`streamlit` é permitido apenas para o painel de implantação (pasta `app/`) e `pytest` apenas para testes (`requirements-dev.txt`). Nenhuma outra dependência nova."

Registre a emenda em `docs/registro-de-correcoes.md`.

---

## BLOCO 1: para `/speckit.specify` (o quê e por quê)

**Contexto.** O projeto `cafe-ml` prevê a variação acumulada do IPCA do café moído nos 12 meses seguintes. As Fases A (coleta e EDA) e B (modelagem e avaliação, scripts 08 a 11) estão concluídas. A Fase C completa o que o modelo oficial do relatório final (CRISP-DM etapas 1 a 6) exige e ainda não existe: métricas completas, diagnóstico de overfitting, análise de erros, implantação e monitoramento. Ela também testa uma limitação apontada no relatório: o café moído vendido no Brasil é, em geral, um blend de arábica e conilon, e o projeto usou só o arábica. Nunca simule ou invente dados.

**Histórias de usuário.**
1. Como autor, quero a tabela de métricas do modelo oficial (acurácia, precisão, recall, F1 e AUC-ROC) para os 4 modelos de classificação, além das métricas de decisão, para preencher a seção 5.1 do relatório.
2. Como autor, quero comparar o desempenho no treino, na validação cruzada e no teste de cada modelo para escrever o diagnóstico de overfitting e underfitting (seção 4.3).
3. Como autor, quero a lista dos meses em que o modelo final (Random Forest de classificação) errou, com o tipo de erro e a variação real, para a análise de erros (seção 5.3).
4. Como autor, quero saber se o preço do robusta acrescenta algo ao arábica (correlação entre os dois e uma variante do modelo com robusta), para responder à dúvida do blend arábica e conilon (seções 5.2 e 6.5).
5. Como autor, quero um script de previsão em lote e um painel simples em Streamlit, com um controle básico de mudança nos dados (drift), para as seções 6.1 e 6.4.
6. Como autor, quero testes automáticos simples e a documentação de reprodução atualizada, para afirmar no relatório que o projeto é reprodutível e testável.

**Requisitos testáveis.**
- RF-01 Reprodutibilidade antes de tudo: rodar de novo 06, 08, 09 e 10 com os dados já existentes MUST reproduzir exatamente as métricas da Fase B. Valores esperados no teste: macro-F1 0,4107 (maioria), 0,2993 (persistência do sinal), 0,4995 (logística), 0,5227 (RF); acurácia balanceada 0,5000, 0,2891, 0,5043, 0,5261; RMSE 35,0413 (média), 55,8725 (persistência), 37,9301 (Ridge), 38,4511 (RF regressão). Qualquer diferença: parar e me mostrar.
- RF-02 Métricas completas no teste, para os 4 modelos de classificação: acurácia, precisão, recall e F1 por classe (alta e queda), macro-F1, acurácia balanceada, VN, FP, FN, VP e AUC-ROC (logística e RF, com `predict_proba`; baselines: "n/d"). Conferência obrigatória, calculada das matrizes de confusão da Fase B: acurácia 0,6970 (maioria), 0,3636 (persistência), 0,5455 (logística), 0,5758 (RF); F1 da classe alta 0,8214, 0,5116, 0,6512, 0,6818. Gerar curva ROC da logística e do RF.
- RF-03 Diagnóstico de overfitting: para os 8 modelos, métrica no treino (modelo final ajustado nas 72 linhas, previsão nas mesmas 72), na validação cruzada (nota agrupada da configuração escolhida, já em `validacao_cruzada.csv`) e no teste. Classificação: macro-F1, acurácia balanceada e acurácia. Regressão: RMSE e MAE. Coluna com a diferença treino menos teste.
- RF-04 Análise de erros do RF de classificação: uma linha por mês do teste, com o real, o previsto, a probabilidade de alta, `alvo_acum_12m` e o tipo (VP, VN, FP, FN). Resumo por ano (2023, 2024, 2025) e por tipo de erro, com a média e o máximo de `alvo_acum_12m` nos meses errados. Mesma contagem para a logística, para comparação.
- RF-05 Robusta: ler a coluna "Coffee, Robusta" da mesma planilha Pink Sheet já usada no script 05 (sem novo download), gravar `robusta.csv` sem alterar `arabica.csv`, e criar `robusta_usd_kg` e `robusta_usd_kg_var3m/6m/12m` no dataset. Todas as colunas que já existiam no `dataset_mensal.csv` MUST continuar idênticas (comparar com uma cópia de segurança). Calcular a correlação entre arábica e robusta (níveis, var6m e var12m) no treino (2016-01 a 2021-12) e em todo o período.
- RF-06 Variante com robusta: as 13 variáveis mais `robusta_usd_kg_var6m` e `robusta_usd_kg_var12m`, mesmo protocolo da Fase B (mesma CV, grades, pesos, semente e tolerâncias), modelos salvos em arquivo separado (`modelos_treinados_robusta.joblib`). Tabela lado a lado: modelo, nota agrupada na CV e métricas no teste, versão base contra versão com robusta. A variante não substitui o modelo final.
- RF-07 Previsão em lote: script que recebe um mês (padrão: o último mês com todas as 13 variáveis), usa o RF de classificação final e grava classe prevista e probabilidade de alta, mais a previsão da logística para comparação, marcadas como indicativas. Inclui um controle simples de drift: z-score de cada variável do mês em relação à média e ao desvio do treino, com alerta quando |z| > 3.
- RF-08 Painel Streamlit (`app/painel.py`), só leitura, sem treinar nada: (a) série do IPCA do café moído e da variação em 12 meses; (b) previsão do último mês (classe, probabilidade, aviso de resultado indicativo); (c) tabela de métricas completas e matriz de confusão do RF; (d) importância das variáveis; (e) alertas de drift; (f) limitações em texto curto. Executa com `streamlit run app/painel.py`.
- RF-09 Testes com pytest (`tests/`): divisão temporal (72 e 33 linhas, intervalo de 12 meses, sem sobreposição de datas), ausência de vazamento (ONI com defasagem mínima de 2 meses; nenhuma variável do modelo com dado posterior ao mês), reprodução das métricas do RF-01 e do RF-02 com tolerância de 1e-4.
- RF-10 Documentação: README atualizado (passo a passo de 01 a 16, painel e testes), arquivo `LICENSE` (MIT, autor Marcio Rodrigues, 2026), `requirements-lock.txt` gerado com `pip freeze`, `requirements-dev.txt` com pytest, e o pacote de retorno `docs/pacote-de-retorno-faseC.md`.

**Critérios de aceitação.** (1) RF-01 confirmado antes de qualquer script novo. (2) Todas as tabelas em `relatorio/tabelas/` e figuras numeradas a partir de `13_` em `relatorio/figuras/`. (3) Nenhum modelo da Fase B é retreinado com mudança de configuração. (4) Os resultados são relatados como estão, inclusive se a variante com robusta for pior ou igual. (5) `pytest` passa. (6) O painel abre sem erro.

**Fora de escopo.** Recoletar dados das APIs, mudar as 13 variáveis do modelo principal, mudar grades ou hiperparâmetros, redes neurais, API web, hospedar o painel na internet.

---

## BLOCO 2: para `/speckit.plan` (como)

- Python 3.12 no `.venv` existente. Instalar `streamlit` (painel) e `pytest` (`requirements-dev.txt`). Antes, verificar compatibilidade com as versões instaladas; se houver conflito, parar e me mostrar.
- Manter o estilo: scripts simples e numerados, `python src/NN_nome.py` da raiz, configuração só em `src/config.py`, sem classes nem camadas extras.
- `config.py`: acrescentar `FEATURES_MODELO_ROBUSTA = FEATURES_MODELO + ["robusta_usd_kg_var6m", "robusta_usd_kg_var12m"]`, `LIMITE_DRIFT_Z = 3` e o valor esperado das métricas da Fase B para os testes.
- Alterações em scripts existentes (mínimas): `05_ler_arabica.py` passa a gravar também `robusta.csv`; `06_montar_dataset.py` passa a juntar `robusta.csv` e criar as variações do robusta, sem mudar nada do que já existia. Fazer cópia de segurança de `dataset_mensal.csv` antes e comparar as colunas antigas depois.
- Scripts novos: `12_metricas_completas.py` (RF-02; tabela `metricas_classificacao_completas.csv`, `previsoes_teste_proba.csv`, figura `13_curvas_roc.png`); `13_diagnostico_overfitting.py` (RF-03; tabela `diagnostico_treino_cv_teste.csv`, figura `14_treino_cv_teste.png`); `14_analise_erros.py` (RF-04; tabelas `erros_rf_classificacao.csv` e `erros_resumo.csv`, figura `15_erros_rf_no_tempo.png`, com a série real e os meses marcados como acerto, FP e FN); `15_sensibilidade_robusta.py` (RF-05 e RF-06; tabelas `correlacao_arabica_robusta.csv` e `sensibilidade_robusta.csv`, figura `16_arabica_vs_robusta.png` com as duas séries em base 100); `16_prever_lote.py` (RF-07; tabelas `previsao_lote_<AAAA-MM>.csv` e `monitoramento_drift_<AAAA-MM>.csv`).
- `app/painel.py` (RF-08): lê os CSVs e o `modelos_treinados.joblib`; não treina nada. Depois de abrir, o autor tira 3 capturas de tela e salva como `relatorio/figuras/17_painel_previsao.png`, `18_painel_metricas.png` e `19_painel_drift.png`.
- `tests/` (RF-09): `test_divisao_temporal.py`, `test_sem_vazamento.py` e `test_reproducao_metricas.py`.
- O script 11 (previsão ilustrativa de 2026-09) fica como está; o autor aprova seu uso como demonstração da implantação. Corrigir em `docs/pacote-de-retorno-faseb.md` a frase sobre a aprovação, com a data real (2026-11-28).

---

## BLOCO 3: para `/speckit.tasks`

Gere as tarefas nesta ordem, com uma parada para minha revisão nos pontos marcados (PARADA):

1. T001 Emenda da constituição já aplicada (BLOCO 0): conferir versão 1.2.0.
2. T002 Reprodução da Fase B (RF-01): rodar 06, 08, 09 e 10 com os dados existentes e comparar com os valores esperados. PARADA.
3. T003 Robusta nos dados (RF-05): cópia de segurança, alterar 05 e 06, rodar, comparar colunas antigas, imprimir correlações. PARADA.
4. T004 Métricas completas (RF-02), conferindo os valores esperados. PARADA.
5. T005 Diagnóstico de overfitting (RF-03).
6. T006 Análise de erros (RF-04). PARADA.
7. T007 Variante com robusta (RF-06). PARADA.
8. T008 Previsão em lote e drift (RF-07).
9. T009 Painel Streamlit (RF-08). PARADA para eu abrir o painel e tirar as capturas.
10. T010 Testes (RF-09), `pytest` passando.
11. T011 Documentação (RF-10): README, LICENSE, requirements-lock, requirements-dev, pacote de retorno.

---

## BLOCO 4: para `/speckit.implement`

Implemente as tarefas uma por vez. Depois de cada uma: mostre a saída completa do terminal, os arquivos criados ou alterados e espere minha aprovação antes do commit. Nas tarefas com PARADA, não continue sem minha confirmação. Se algum número esperado não bater, se uma coluna não existir na planilha ou se aparecer qualquer erro, pare, mostre e registre em `docs/registro-de-correcoes.md`. Não crie nada que não esteja nas tarefas (nenhuma previsão, figura ou tabela extra).

---

## BLOCO 5: pacote de retorno (pedir ao final)

Gere `docs/pacote-de-retorno-faseC.md` com, copiados das saídas reais e sem resumir números: (1) saída completa de cada script rodado (02 a 16, os que foram executados) e do `pytest`; (2) conteúdo integral das tabelas novas (`metricas_classificacao_completas.csv`, `diagnostico_treino_cv_teste.csv`, `erros_rf_classificacao.csv`, `erros_resumo.csv`, `correlacao_arabica_robusta.csv`, `sensibilidade_robusta.csv`, `previsao_lote_*.csv`, `monitoramento_drift_*.csv`); (3) lista das figuras geradas (13 a 19); (4) versões exatas das bibliotecas (`requirements-lock.txt`); (5) entradas novas do registro de correções; (6) lista de commits da Fase C.
