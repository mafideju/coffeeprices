<!--
Sync Impact Report
Version change: 1.2.0 -> 1.3.0 (MINOR; emenda aprovada pelo autor em 2026-12-11)
Modified principles: II (acrescentada a regra "as-of"); III (acrescentados: modelo de
produção, uso do teste na Fase D e pré-registro obrigatório; nada removido)
Added sections: nenhuma (acrescentados itens em Additional Constraints: dados,
dependências, implantação e atualização de dados)
Removed sections: nenhum
Templates requiring updates: nenhum alterado; spec/plan/tasks da Fase D devem seguir
as novas regras.
Follow-up TODOs: nenhum.

Histórico anterior
Version change: 1.1.0 -> 1.2.0 (MINOR; emenda aprovada pelo autor em 2026-11-28)
Modified principles: III (acrescentados: métricas complementares, uso do teste, modelo
final e análise de sensibilidade; nada removido)
Added sections: nenhuma (acrescentados itens em Additional Constraints: dados e
dependências)
Removed sections: nenhum
Templates requiring updates: nenhum alterado; plan/spec/tasks da Fase C devem seguir
as novas regras.
Follow-up TODOs: nenhum.

Histórico anterior
Version change: 1.0.0 -> 1.1.0
Modified principles: II (esclarecimento da climatologia); III (divisão com intervalo
de segurança, métricas de decisão e critério de aceitação)
Added sections: nenhuma
Removed sections: nenhum
-->

# Constituição do Projeto Café

## Core Principles

### I. Dados Reais e Reprodutibilidade
O projeto MUST usar dados reais obtidos de fontes identificáveis. É proibido inventar,
simular ou mockar dados e resultados apresentados como reais. As coletas e transformações
MUST ser reproduzíveis; quando houver aleatoriedade, MUST usar sementes fixas.

### II. Integridade Temporal e Ausência de Vazamento
Cada variável explicativa MUST usar somente informação disponível até o mês previsto.
O alvo MUST representar a variação acumulada do IPCA do café moído entre t+1 e t+12.
O ONI MUST usar defasagem mínima de dois meses. Anomalias climáticas MUST usar médias
calculadas somente até `ANO_FIM_TREINO`, nunca com dados do teste. Nenhuma etapa pode usar informação futura como
entrada do modelo.

Regra "as-of": para fontes com data de divulgação (Conab), no mês _t_ MUST entrar somente
o que foi divulgado até o último dia de _t_. Vale a data de divulgação pública, não a data
impressa no documento.

### III. Validação Temporal e Baseline Obrigatório
A divisão entre treino e teste MUST respeitar o tempo e nunca embaralhar as observações:
treino de 2016-01 a 2021-12, intervalo de segurança de 12 meses (2022, descartado) e teste
de 2023-01 em diante. O intervalo existe porque o alvo olha 12 meses à frente: sem ele, o
alvo das últimas linhas de treino cairia dentro do teste. Na modelagem, o tamanho do
intervalo vem de `GAP_MESES` em `src/config.py`. `ANO_FIM_TREINO` (2022) continua sendo
usado apenas na coluna `periodo` e na climatologia das anomalias (Princípio II), e MUST NOT
definir o treino da modelagem. Ajustes de hiperparâmetros MUST usar validação temporal com
o mesmo intervalo, apenas sobre o treino. O teste MUST ser usado uma única vez, ao final, para decisões de modelagem; leituras adicionais seguem o parágrafo "Uso do teste" (v1.2.0).

Todo modelo MUST ser comparado com baselines. As métricas de decisão são: macro-F1 e
acurácia balanceada na classificação; RMSE e MAE na regressão. MAPE e acurácia simples
MUST NOT ser métricas de decisão, porque o alvo cruza zero e as classes são desbalanceadas
no teste. Se um modelo não superar os baselines, o resultado MUST ser relatado como está,
sem alterar a metodologia para melhorá-lo. Um resultado modesto, porém bem analisado, é
aceitável.

Métricas complementares: o modelo oficial do relatório final da disciplina exige acurácia,
precisão, recall, F1 e AUC-ROC. Essas métricas MUST ser reportadas como complementares,
junto com as métricas de decisão (macro-F1 e acurácia balanceada), sempre com a ressalva
de que a acurácia simples engana no teste desbalanceado (70% de alta). Precisão, recall e
F1 MUST ser informados por classe (alta e queda). AUC-ROC só para modelos que produzem
probabilidade. As métricas complementares MUST NOT mudar nenhuma decisão de modelagem.

Uso do teste: leituras adicionais do teste são permitidas apenas para calcular métricas
complementares, diagnóstico de overfitting e análise de erros dos mesmos modelos
congelados da Fase B. Retreinar, mudar variáveis, grades, pesos ou hiperparâmetros olhando
o teste continua proibido.

Modelo final: o modelo final para implantação é o Random Forest de classificação
(`rf_classificacao`), escolhido pelo autor em 2026-11-28, depois da avaliação no teste. A
escolha MUST ser descrita como posterior ao teste, com a informação de que a validação
cruzada favoreceu a regressão logística (macro-F1 agrupado 0,7778 contra 0,5982).

Análise de sensibilidade: variante pré-registrada com o preço internacional do robusta
(proxy do conilon): mesmas 13 variáveis mais `robusta_usd_kg_var6m` e
`robusta_usd_kg_var12m`, mesmo protocolo (mesma validação cruzada, grades, pesos, semente
e tolerâncias). O resultado MUST ser relatado como está e MUST NOT substituir o modelo
final nem as 13 variáveis do modelo principal.

Modelo de produção (v1.3.0): a partir da Fase D, o modelo de produção é a variante com
robusta (`rf_classificacao` com as 15 variáveis de `FEATURES_MODELO_ROBUSTA`, mais os
blocos aprovados pela regra pré-registrada), adotada na revisão que atendeu à avaliação do
relatório final. A escolha é posterior ao teste e a validação cruzada quase não confirmou o
ganho (RF 0,5982 para 0,6453; logística 0,7778 para 0,7498). O modelo de 13 variáveis da
Fase B fica como referência histórica. A avaliação independente vem do monitoramento
prospectivo, com meses que nenhum modelo viu. Esta adoção é a exceção, aprovada pelo autor,
à proibição de substituição do parágrafo "Análise de sensibilidade" (v1.2.0), que continua
valendo para a Fase C.

Uso do teste na Fase D: toda leitura do teste é não independente e não decide nada.

Pré-registro obrigatório: hipóteses, variáveis, regra de decisão e limiares de alerta MUST
ser registrados em documento commitado antes de qualquer resultado que envolva o alvo.

### IV. Simplicidade e Configuração Central
O código MUST preferir soluções curtas, legíveis e adequadas a quem está começando em
Python e Machine Learning, sem abstrações ou dependências desnecessárias. As configurações
compartilhadas, incluindo caminhos, períodos, URLs e identificadores de séries, MUST ficar
em `src/config.py`; scripts não devem duplicar esses valores. Cada script de etapa MUST
poder ser executado da raiz do projeto com `python src/NN_nome.py`. Segredos MUST ficar
fora do código.

### V. Spec-Driven Development e Mudanças Controladas
O trabalho de implementação MUST seguir os artefatos e o fluxo Spec Kit acordados. Mudanças
na definição do alvo, divisão temporal, variáveis, modelos, métricas ou período de análise
MUST ser apresentadas ao autor e aprovadas antes de serem aplicadas. Cada correção MUST
ser registrada em `docs/registro-de-correcoes.md` e ter seu próprio commit Conventional
Commits, com tipo e descrição em inglês.

## Additional Constraints

Os dados são mensais, de nível nacional, cobrindo o período definido em `src/config.py`.
As dependências MUST permanecer mínimas: pandas, numpy, requests, matplotlib e openpyxl
para coleta e análise; scikit-learn somente na fase de modelagem. A inclusão de nova
dependência exige justificativa. Resultados, limitações, ausências e problemas de qualidade
das fontes MUST ser descritos com transparência. Correlações com alvos de janelas futuras
sobrepostas não podem ser apresentadas como evidência causal.

Dados: a Fase C MUST NOT recoletar dados das APIs: usa os arquivos já presentes em
`dados/brutos/` (retrato até 2026-09), para manter os números comparáveis ao relatório
parcial. A única leitura nova é a coluna 'Coffee, Robusta' da mesma planilha Pink Sheet já
baixada.

Dependências: `streamlit` é permitido apenas para o painel de implantação (pasta `app/`) e
`pytest` apenas para testes (`requirements-dev.txt`). Nenhuma outra dependência nova.

Dados (Fase D): fontes novas (boletins da Conab, dados históricos das estações automáticas
do INMET, 3 pontos novos do NASA POWER) entram só por acréscimo. O snapshot de 2026-11-28
continua sendo a referência das Fases B e C; ao fim da Fase D, MUST ser guardado um
snapshot novo de `dados/brutos/`.

Dependências (Fase D): `pdfplumber` somente se aprovado pelo autor, e MUST ser registrado
no `requirements-lock.txt`. Isso é exceção à frase "Nenhuma outra dependência nova".

Implantação: a política de alertas pré-registrada (estados "tendência de queda",
"tendência de alta" e "sem indicação", alertas A1 a A5 e textos fixos) é regra do painel e
da previsão de produção.

Atualização de dados (opcional): só por acréscimo; meses já usados MUST NOT mudar;
revisões das fontes MUST ir para uma tabela de revisões.

## Development Workflow

Os scripts de coleta e análise MUST ser executados individualmente e na ordem documentada
no README. A saída de cada etapa MUST ser inspecionada e validada antes de iniciar a
seguinte. Correções devem ser mínimas, baseadas em evidência da fonte ou do arquivo real,
e acompanhadas do registro definido no princípio V. Antes de concluir uma alteração,
devem ser executadas as verificações existentes mais específicas que cubram o comportamento
alterado. Antes de interpretar respostas externas, deve-se conferir a documentação oficial
e inspecionar o formato realmente retornado, inclusive se for XML em vez de JSON.

## Governance

Esta constituição governa as decisões do projeto e deve ser consultada ao especificar,
planejar, implementar ou revisar mudanças. Alterações a ela exigem justificativa e aprovação
do autor. A versão segue SemVer: MAJOR para mudanças incompatíveis nas regras, MINOR para
novos princípios ou requisitos materiais e PATCH para esclarecimentos sem mudança de sentido.
A conformidade deve ser revisada em cada mudança relevante e antes de seu commit. Qualquer
conflito entre uma alteração proposta e as regras metodológicas deve ser levado ao autor
antes da implementação.

**Version**: 1.3.0 | **Ratified**: 2026-10-09 | **Last Amended**: 2026-12-11
