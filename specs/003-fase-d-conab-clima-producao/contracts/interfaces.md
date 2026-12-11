# Interfaces (Fase D)

O projeto não tem API. As interfaces são a linha de comando dos scripts novos, as funções públicas dos módulos auxiliares e o painel. Os formatos dos arquivos estão em `../data-model.md`. Mensagens de erro nunca incluem caminho da máquina.

## Linha de comando

| Comando | Argumentos | Entradas | Saídas | Saída 1 (erro) |
|---|---|---|---|---|
| `python src/17_conab_levantamentos.py [--extrair] [--offline]` | `--extrair`: lê os PDFs com `pdfplumber` e grava o rascunho `conab_extraido.csv` (sempre `conferido = não`); `--offline`: não baixa nada | `dados/brutos/conab/boletins.csv`, `conab_levantamentos.csv`, `pdf/` | PDFs e SHA-256, rascunho, `conab_validacao.csv` | tabela ausente, linha sem `conferido = sim`, soma ou ordem de datas inválidas, PDF listado e ausente em `--offline` |
| `python src/18_clima_bahia.py [--offline]` | `--offline`: nunca usa a rede; lê primeiro `dados/brutos/inmet/` e `clima_pontos_bahia.csv` e, só se faltar CSV de estação, extrai do ZIP do cache (adendo 3.7e) | NASA POWER e ZIPs do INMET (ou arquivos locais) | `clima_pontos_bahia.csv`, `inmet_mensal.csv`, `inmet_completude.csv` | estação com menos de 50% de meses válidos em 2015 a 2022 (pergunta ao autor), formato do INMET não reconhecido |
| `python src/19_dataset_faseD.py` | — | `dataset_mensal.csv`, `conab_levantamentos.csv`, `clima_pontos_bahia.csv` | `dataset_mensal_faseD.csv` | colunas antigas diferentes do dataset original, levantamento não conferido |
| `python src/20_eda_faseD.py` | — | `dataset_mensal_faseD.csv`, tabelas de 17 e 18 | 4 tabelas e figuras 20 a 23 | arquivo de entrada ausente (diz o script a rodar) |
| `python src/21_avaliar_blocos.py [--somente-r]` | `--somente-r`: US1 e US2, só a variante R (reprodução, modelo de produção e política de alertas dos 33 meses), sem dado novo | `dataset_mensal_faseD.csv` (sem `--somente-r`), `modelagem_treino.csv`, `modelagem_teste.csv`, arquivos da Fase B | tabelas do 21 (a completa grava também `modelo_producao_resumo_faseD.csv`, versionado), `modelo_producao.joblib` e `.json` (em `dados/`, fora do Git), `politica_alertas_teste.csv` (e `politica_alertas_teste_final.csv` se o modelo final não for R), figura 24 | hash da Fase B diferente, R fora de 1e-4, valor ausente nas variáveis de uma variante |
| `python src/22_prever_producao.py [AAAA-MM]` | mês opcional; padrão: último com todas as variáveis de produção | `modelo_producao.*`, `dataset_mensal_faseD.csv`, `clima_pontos_bahia.csv` (NASA POWER, nunca `inmet_mensal.csv` para alertas), `conab_levantamentos.csv` | `previsao_producao_`, `alertas_`, `monitoramento_drift_producao_`, `contexto_conab_`, `contexto_chuva_bahia_` | formato do mês inválido, mês ausente, variável ausente no mês |
| `python src/23_atualizar_dados.py` (opcional) | — | fontes recoletadas | `dados/brutos/atualizacao_AAAA-MM-DD/`, `revisoes_fontes.csv`, `dataset_mensal_faseD_atualizado.csv` | recoleta falhou; nunca altera o snapshot |

Saída 0: concluído. Toda execução tem a saída completa guardada em `docs/saidas-faseD/saida_<script>.txt` (UTF-8, versionada com a história). Todos os scripts imprimem o que gravaram; os que usam o teste imprimem "leitura não independente".

O `22` nunca treina e nunca lê o teste (`modelagem_teste.csv`). O `21` só lê o teste para as métricas marcadas "leitura não independente", nunca para decidir.

## Funções públicas dos módulos

### `src/alertas.py`

```text
avaliar_alertas(p_rf, classe_rf, classe_logistica, z_producao, meses_desde_conab,
                atraso_clima_bahia_meses, z_chuva_3m, janela_seca) -> dict
```

- `p_rf`: probabilidade de alta do RF de produção.
- `classe_rf`, `classe_logistica`: 0 ou 1.
- `z_producao`: `{variável: z}` das variáveis de produção.
- `meses_desde_conab`: inteiro; `atraso_clima_bahia_meses`: inteiro.
- `z_chuva_3m` e `janela_seca`: `{ponto: valor}` para DOM_BASILIO e PIATA (`None` quando não calculável).
- Devolve `{"estado": str, "alertas": [{"codigo", "texto", "valor", "muda_estado"}]}`.
- Limiares e textos vêm de `config.py` (nada fixo na função).

```text
z_producao(pipeline, X) -> {variável: z}      # ddof = 0 (pré-registro 3.6c)
classes_dos_modelos(pipeline_rf, pipeline_logistica, X) -> (p_rf, classe_rf, classe_logistica)
e_janela_seca(media_climatologica) -> bool      # True se < 0,5 mm/dia; exatamente 0,5 não é seca (3.6d)
```

`classes_dos_modelos` devolve P pelo `predict_proba` do RF e as classes pelo `predict()` de cada pipeline (limiar 0,5 do modelo, 3.6e); nunca recalcula a classe pelos limiares 0,40 e 0,65, que valem só para o estado.

### `src/conab_asof.py`

```text
validar_levantamentos(tabela) -> DataFrame de validação
variaveis_conab(meses, levantamentos) -> DataFrame (mes + variáveis e colunas auxiliares)
```

`variaveis_conab` aplica a regra "as-of": para cada mês, o levantamento de maior (`data_divulgacao`, `safra`, `levantamento`) com `data_divulgacao` ≤ último dia do mês; mês sem levantamento fica ausente.

```text
trocas_de_sinal(serie) -> int     # H5: contagem de trocas de sinal da variação anual do arábica
```

### `src/clima_bahia.py`

```text
power_json_para_tabela(json_resposta, ponto) -> DataFrame
ler_inmet_csv(origem) -> DataFrame horário padronizado
agregar_inmet(horario, minimo_horas=0.80) -> DataFrame mensal
anomalia_mensal(serie, ano_fim_climatologia) -> Series
defasar(serie, meses) -> Series
media_pontos(tabela_pontos, pontos) -> Series  # média simples; exige todos os pontos no mês (skipna=False, 3.7d)
z_chuva_3m(serie_mensal, mes_previsao) -> (z, media_climatologica, janela_seca, meses_da_janela)
atraso_clima_bahia(tabela_pontos, mes_previsao, pontos) -> int | None  # meses desde o mais antigo dos últimos meses com dado (3.7b)
```

`z_chuva_3m`: a janela são 3 meses de calendário consecutivos que terminam no último mês com dado do ponto até `mes_previsao`; se faltar algum, devolve `None` (3.7a). `atraso_clima_bahia` e `z_chuva_3m` só leem o NASA POWER (3.7c).

### `src/blocos.py`

```text
decidir(notas, tolerancia=0.03) -> dict   # regra da seção 3.3 do pré-registro
```

## Painel (`streamlit run app/painel.py`)

Só leitura: não treina, não grava e não lê `dados/brutos/`. Se faltar arquivo, mostra o script a rodar e para a aba.

| Aba | Conteúdo | Fonte |
|---|---|---|
| Previsão | Série do IPCA; estado do mês em destaque; probabilidades marcadas como indicativas; alertas A1 a A5; os 4 textos fixos; modelo de 13 variáveis só como referência | `dataset_mensal.csv`, `previsao_producao_*.csv`, `alertas_*.csv` |
| Métricas e variáveis | Métricas do modelo de produção com aviso de leitura não independente; importâncias; comparação das 4 variantes | `comparacao_blocos_faseD.csv`, `coeficientes_importancias_faseD.csv`, `modelo_producao_resumo_faseD.csv` (variáveis, hiperparâmetros e origem; nunca `modelo_producao.*`) |
| Drift | z das variáveis de produção | `monitoramento_drift_producao_*.csv` |
| Contexto da família produtora | Último levantamento da Conab; chuva dos últimos 12 meses contra o normal; A5; só dados regionais públicos | `contexto_conab_*.csv`, `contexto_chuva_bahia_*.csv` |
| Limitações | Modelo escolhido depois do teste (variante com robusta, adotada na revisão); teste de 33 linhas; Bahia com cerca de 7% da produção; Piatã em pane no catálogo do INMET; previsões indicativas | texto fixo |

Nenhuma tela contém recomendação de compra, venda, segurança de safra ou estocagem, nem dado da propriedade da família. Capturas pelo autor: `25_painel_previsao_producao.png` e `26_painel_contexto_familia.png`.
