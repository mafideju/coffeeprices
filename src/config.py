"""Configurações centrais do projeto. Edite aqui, e só aqui."""
from datetime import date
from pathlib import Path

# --- Pastas (criadas automaticamente) ---
RAIZ = Path(__file__).resolve().parent.parent
DADOS_BRUTOS = RAIZ / "dados" / "brutos"
DADOS_PROCESSADOS = RAIZ / "dados" / "processados"
FIGURAS = RAIZ / "relatorio" / "figuras"
TABELAS = RAIZ / "relatorio" / "tabelas"
for pasta in (DADOS_BRUTOS, DADOS_PROCESSADOS, FIGURAS, TABELAS):
    pasta.mkdir(parents=True, exist_ok=True)

# --- Período ---
ANO_INICIO = 2016                 # primeiro ano do dataset final
ANO_COLETA_INICIO = ANO_INICIO - 1  # coletamos 1 ano antes para calcular defasagens
ANO_FIM = date.today().year
ANO_FIM_TREINO = 2022             # usado só na coluna "periodo" e na climatologia das anomalias; a modelagem usa GAP_MESES
GAP_MESES = 12                    # o alvo olha 12 meses à frente: linhas cujo alvo invade o teste não servem

# --- Variáveis explicativas candidatas (dicionário de dados) ---
# Fora da lista de propósito: "oni" sem defasagem (regra: defasagem mínima de 2 meses),
# chuva_mm_dia e temp_min_c brutos (usamos as anomalias), alvos e "periodo".
# As colunas "_l0" já representam o valor do próprio mês, por isso não repetimos as originais.
FEATURES_CANDIDATAS = [
    "mes_sen", "mes_cos",
    "acum3_passado", "acum12_passado",
    "variacao_mensal_l0", "variacao_mensal_l1", "variacao_mensal_l3",
    "variacao_mensal_l6", "variacao_mensal_l12",
    "cambio_medio_l0", "cambio_medio_l3", "cambio_medio_l6", "cambio_medio_l12",
    "arabica_usd_kg_l0", "arabica_usd_kg_l3", "arabica_usd_kg_l6", "arabica_usd_kg_l12",
    "cambio_medio_var3m", "cambio_medio_var6m", "cambio_medio_var12m",
    "arabica_usd_kg_var3m", "arabica_usd_kg_var6m", "arabica_usd_kg_var12m",
    "chuva_anom_l0", "chuva_anom_l3", "chuva_anom_l6", "chuva_anom_l9", "chuva_anom_l12",
    "tempmin_anom_l0", "tempmin_anom_l3", "tempmin_anom_l6", "tempmin_anom_l9", "tempmin_anom_l12",
    "oni_l2", "oni_l6", "oni_l12",
]

# --- Modelagem (Fase B) ---
# 13 variáveis fixas, escolhidas pelas hipóteses (H2, H3, H4, H6, H7) e não por ranking de correlação.
FEATURES_MODELO = [
    "cambio_medio_var6m", "cambio_medio_var12m",
    "arabica_usd_kg_var6m", "arabica_usd_kg_var12m",
    "chuva_anom_l3", "chuva_anom_l6",
    "tempmin_anom_l3", "tempmin_anom_l6",
    "oni_l6", "oni_l12",
    "mes_sen", "mes_cos", "acum12_passado",
]
# Variante da análise de sensibilidade (Fase C): as 13 variáveis mais as variações do robusta.
FEATURES_MODELO_ROBUSTA = FEATURES_MODELO + ["robusta_usd_kg_var6m", "robusta_usd_kg_var12m"]
SEMENTE = 42
TAMANHOS_ESPERADOS = (72, 33)     # (treino, teste), linhas com alvo
N_SPLITS_CV = 3
TAMANHO_VALIDACAO_CV = 12
# Grades do mais simples ao mais complexo (a regra de desempate pega a primeira dentro da tolerância)
GRADE_LOGISTICA_C = [0.01, 0.1, 1, 10]
GRADE_RIDGE_ALPHA = [1000, 100, 10, 1, 0.1]
GRADE_RF_N_ESTIMATORS = 300
GRADE_RF_MAX_DEPTH = [2, 3, 4]
GRADE_RF_MIN_SAMPLES_LEAF = [10, 5]
TOLERANCIA_MACRO_F1 = 0.03        # absoluta
TOLERANCIA_RMSE = 0.03            # relativa (3%)

# --- Fase C: métricas complementares e modelo final ---
MODELO_FINAL = "rf_classificacao"  # escolhido pelo autor em 2026-11-28, depois da avaliação no teste
MODELO_COMPARACAO = "logistica"    # a validação cruzada favoreceu a logística (0,7778 contra 0,5982)
AVISO_TESTE = "resultados indicativos: teste com 33 linhas (cerca de 3 janelas independentes)"
RESSALVA_ACURACIA = ("A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre "
                     "prevê alta tem acurácia 0,6970 e não acerta nenhuma queda.")
# (acurácia, F1 da classe alta) no teste, calculados das matrizes de confusão da Fase B
ACURACIA_E_F1_ESPERADOS = {
    "baseline_maioria": (0.6970, 0.8214),
    "baseline_persistencia_sinal": (0.3636, 0.5116),
    "logistica": (0.5455, 0.6512),
    "rf_classificacao": (0.5758, 0.6818),
}
TOLERANCIA_REPRODUCAO = 1e-4
# macro-F1 e acurácia balanceada (classificação) e RMSE (regressão) no teste, da Fase B (4 casas)
METRICAS_ESPERADAS_FASE_B = {
    "baseline_maioria": {"macro_f1": 0.4107, "acuracia_balanceada": 0.5000},
    "baseline_persistencia_sinal": {"macro_f1": 0.2993, "acuracia_balanceada": 0.2891},
    "logistica": {"macro_f1": 0.4995, "acuracia_balanceada": 0.5043},
    "rf_classificacao": {"macro_f1": 0.5227, "acuracia_balanceada": 0.5261},
    "baseline_media": {"rmse": 35.0413},
    "baseline_persistencia": {"rmse": 55.8725},
    "ridge": {"rmse": 37.9301},
    "rf_regressao": {"rmse": 38.4511},
}
LIMITE_DRIFT_Z = 3                # alerta de drift quando |z| do mês passa de 3 desvios do treino

# --- IPCA café moído (SIDRA) ---
# Cole aqui os links de API gerados no SIDRA (veja o README, passo 2).
# Use 2 links: um para o período antigo e outro para a tabela 7060 (2020 em diante).

# Série histórica: tabela 1419 (2015–2019).
# Série recente: tabela 7060 (2020 em diante).
URLS_IPCA_CAFE = [
    (
        "https://apisidra.ibge.gov.br/values/"
        "t/1419/n1/1/v/63/p/201501-201912/c315/7392"
    ),
    (
        "https://apisidra.ibge.gov.br/values/"
        "t/7060/n1/1/v/63/p/202001-202609/c315/7392"
    ),
]

# --- Câmbio (Banco Central, SGS) ---
# Série mensal do dólar (R$/US$, venda, média do mês). Verificada numericamente em 2026-10-09:
# coincide com a média mensal da série diária SGS 1 (dólar comercial venda). Não é a PTAX;
# a página de metadados do BCB não pôde ser consultada.
SGS_CAMBIO = 3698

# --- Fase D: modelo de produção (só acréscimos; as listas da Fase B e C não mudam) ---
FEATURES_PRODUCAO_BASE = list(FEATURES_MODELO_ROBUSTA)   # 15 variáveis: 13 da Fase B mais as 2 do robusta
MODELO_PRODUCAO_JOBLIB = DADOS_PROCESSADOS / "modelo_producao.joblib"
MODELO_PRODUCAO_JSON = DADOS_PROCESSADOS / "modelo_producao.json"
# Números de partida da variante com robusta (Fase C), reproduzidos pelo script 21 e pelo teste de produção
METRICAS_ESPERADAS_ROBUSTA = {
    "cv": {"rf_classificacao": 0.6453, "logistica": 0.7498, "ridge": 31.2784, "rf_regressao": 34.6379},
    "teste": {
        "rf_classificacao": {"macro_f1": 0.6330, "acuracia_balanceada": 0.6478, "acuracia": 0.6667,
                             "f1_alta": 0.7442, "auc_roc": 0.7391},
        "ridge": {"rmse": 32.2740},
        "rf_regressao": {"rmse": 27.3014},
    },
    "tolerancia": 1e-4,
}

# --- Fase D: política de alertas (pré-registro 3.4 e adendos 3.6 e 3.7; limiares fixados por raciocínio, nunca ajustados no teste) ---
LIMIAR_QUEDA = 0.40               # P <= 0,40: "tendência de queda"
LIMIAR_ALTA = 0.65                # P >= 0,65: "tendência de alta"; entre os dois, "sem indicação" (A2)
# A1 usa LIMITE_DRIFT_Z (|z| > 3, definido acima, o mesmo do script 16)
LIMITE_MESES_CONAB = 6            # A4: levantamento da Conab com mais de 6 meses de calendário
LIMITE_MESES_CLIMA_BAHIA = 2      # A4: último mês de clima da Bahia a mais de 2 meses do mês da previsão
LIMITE_Z_CHUVA = -1               # A5: z da chuva de 3 meses <= -1
LIMITE_CHUVA_SECA_MM_DIA = 0.5    # A5 não se aplica se a média climatológica da janela for menor que isto
JANELA_CHUVA_MESES = 3
PONTOS_ALERTA_CHUVA = ("DOM_BASILIO", "PIATA")
ESTADO_QUEDA = "tendência de queda"
ESTADO_ALTA = "tendência de alta"
ESTADO_SEM_INDICACAO = "sem indicação"
# {valor}, {limite}, {ponto} e {variaveis} são preenchidos por alertas.avaliar_alertas
TEXTOS_ALERTAS = {
    "A1": "Drift: {variaveis} a mais de {limite} desvios da média do treino (maior |z| = {valor}); estado: sem indicação.",
    "A1_nc": "Drift: z não calculável para {variaveis}.",
    "A2": "Sinal fraco: probabilidade de alta de {valor}, entre {limite}; estado: sem indicação.",
    "A3": "Divergência: o RF e a logística de produção preveem classes diferentes ({valor}); estado: sem indicação.",
    "A3_nc": "Divergência: classe de um dos modelos não informada; não calculável.",
    "A4_conab": "Dados defasados: o levantamento da Conab usado tem {valor} meses (limite: mais de {limite}).",
    "A4_conab_nc": "Dados defasados: idade do levantamento da Conab não calculável.",
    "A4_clima": "Dados defasados: o último mês de clima da Bahia está {valor} meses antes do mês da previsão (limite: mais de {limite}).",
    "A4_clima_nc": "Dados defasados: atraso do clima da Bahia não calculável.",
    "A5": "Chuva baixa em {ponto}: z da chuva média dos últimos 3 meses = {valor}, no limite de {limite} ou abaixo.",
    "A5_seca": "Chuva baixa em {ponto}: não se aplica, estação seca (média climatológica da janela menor que {limite} mm/dia).",
    "A5_incompleta": "Chuva baixa em {ponto}: não calculável, janela incompleta (falta algum dos 3 meses); nada foi preenchido.",
}
# Copiados literalmente da seção 3.4 de docs/preregistro-faseD.md
TEXTOS_FIXOS_PAINEL = [
    "Previsão indicativa; não é recomendação de compra, venda ou estocagem.",
    "Alta é confirmação, não ordem de segurar a safra.",
    "O modelo errou justamente nas viradas (2023 e 2025).",
    "Antes de decidir, converse com a cooperativa e com a assistência técnica.",
]

# --- Fase D: clima da Bahia (NASA POWER e INMET; só acréscimos) ---
PONTOS_BAHIA = {
    "DOM_BASILIO": (-13.7565, -41.7677),
    "PIATA": (-13.155556, -41.774167),      # coordenadas da estação INMET A430
    "BRUMADO": (-14.181944, -41.672222),    # coordenadas da estação INMET A433; só validação
}
ESTACOES_INMET = {"A433": "BRUMADO", "A430": "PIATA", "A425": None}   # estação -> ponto do NASA POWER (A425 não tem ponto)
ESTACOES_INMET_OPCIONAIS = ("A425",)
ANO_BAHIA_INICIO = 2015
ANO_CLIMATOLOGIA_INICIO = 2015
ANO_CLIMATOLOGIA_FIM = ANO_FIM_TREINO
INMET_ANO_INICIO = 2015
INMET_ANO_FIM = 2026
INMET_MES_FIM = 6                    # o ZIP de 2026 vai até 30/06; meses depois disso nunca alimentam o modelo
MIN_HORAS_CHUVA = 0.80               # mês válido: pelo menos 80% das horas com registro de chuva
MIN_MESES_VALIDOS_INMET = 0.50       # abaixo disso (2015 a 2022) o 18 para e pergunta ao autor
FUSO_INMET_HORAS = -3                # UTC-3: dia local antes de agrupar
URL_INMET_HISTORICO = "https://portal.inmet.gov.br/dadoshistoricos"
URL_INMET_ZIP = "https://portal.inmet.gov.br/uploads/dadoshistoricos/{ano}.zip"
PASTA_CACHE_INMET = RAIZ.parent / "cache_inmet"      # fora do repositório, ao lado da raiz
PASTA_INMET = DADOS_BRUTOS / "inmet"                  # só os CSV das estações; entra no snapshot

# --- Fase D: levantamentos da Conab (só acréscimos) ---
PASTA_CONAB = DADOS_BRUTOS / "conab"
ARQ_BOLETINS = PASTA_CONAB / "boletins.csv"                  # montado pelo autor (curadoria manual)
ARQ_CONAB_EXTRAIDO = PASTA_CONAB / "conab_extraido.csv"      # rascunho do pdfplumber, sempre conferido = não
ARQ_CONAB_LEVANTAMENTOS = PASTA_CONAB / "conab_levantamentos.csv"   # conferido pelo autor; só essa tabela vale
PASTA_PDF_CONAB = PASTA_CONAB / "pdf"                        # PDFs baixados; fora do Git
ARQ_PDF_CONAB_MANIFESTO = PASTA_CONAB / "pdf_manifesto.csv"  # situação e SHA-256 de cada boletim
ARQ_TABELAS_XLS = PASTA_CONAB / "tabelas_xls.csv"             # fonte alternativa (autor): .xls oficiais da Conab
PASTA_XLS_CONAB = PASTA_CONAB / "xls"                         # .xls baixados; fora do Git
ARQ_XLS_CONAB_MANIFESTO = PASTA_CONAB / "xls_manifesto.csv"   # situação e SHA-256 de cada .xls
TOLERANCIA_SOMA_CONAB = 1.0          # |arábica + conilon - total| em mil sacas
PRIMEIRO_MES_DATASET = "2016-01"
COLUNAS_BOLETINS = ["safra", "levantamento", "url", "data_divulgacao", "data_aproximada", "fonte_da_data"]
COLUNAS_PRODUCAO_CONAB = [
    "prod_total", "prod_total_anterior", "prod_arabica", "prod_arabica_anterior",
    "prod_conilon", "prod_conilon_anterior", "prod_ba_total", "prod_ba_total_anterior",
    "prod_ba_arabica", "prod_ba_arabica_anterior",
]
COLUNAS_CONAB_LEVANTAMENTOS = (
    ["safra", "levantamento", "data_divulgacao", "data_aproximada"] + COLUNAS_PRODUCAO_CONAB
    + ["url", "pagina", "sha256_pdf", "conferido"]
)
TIMEOUT_PDF_CONAB = 60               # segundos por tentativa de download

# --- Fase D: blocos de variáveis (pré-registro 3.2 e 3.3) ---
FEATURES_BLOCO_C = ["conab_var_prod_total", "conab_bienal_arabica"]
FEATURES_BLOCO_B = ["chuva_anom_ba_l3", "chuva_anom_ba_l6"]
VARIANTES_BLOCOS = {
    "R": list(FEATURES_PRODUCAO_BASE),
    "R+C": list(FEATURES_PRODUCAO_BASE) + FEATURES_BLOCO_C,
    "R+B": list(FEATURES_PRODUCAO_BASE) + FEATURES_BLOCO_B,
    "R+C+B": list(FEATURES_PRODUCAO_BASE) + FEATURES_BLOCO_C + FEATURES_BLOCO_B,
}
TOLERANCIA_BLOCOS = 0.03             # a mesma tolerância de desempate da constituição (macro-F1, absoluta)
COLUNAS_AUXILIARES_CONAB = ["conab_safra_ref", "conab_lev_ref", "conab_data_divulgacao_ref",
                            "conab_meses_desde_divulgacao"]   # nunca entram em modelo
ARQ_DATASET_FASE_D = DADOS_PROCESSADOS / "dataset_mensal_faseD.csv"

# --- Clima: pontos de referência em regiões cafeeiras (latitude, longitude) ---
# Coordenadas aproximadas dos municípios; documente e justifique no relatório.
PONTOS_CLIMA = {
    "Sul de Minas (Varginha)": (-21.55, -45.43),
    "Cerrado Mineiro (Patrocinio)": (-18.94, -46.99),
    "Mogiana (Franca)": (-20.54, -47.40),
    "Espirito Santo (Linhares)": (-19.39, -40.07),
}


# # SIDRA/IBGE — IPCA: variação mensal do café moído (%)
# SIDRA_IPCA_CAFE_MOIDO_HISTORICO_URL = (
#     "https://apisidra.ibge.gov.br/values/"
#     "t/1419/n1/1/v/63/p/201501-201912/c315/7392"
# )
#
# SIDRA_IPCA_CAFE_MOIDO_RECENTE_URL = (
#     "https://apisidra.ibge.gov.br/values/"
#     "t/7060/n1/1/v/63/p/202001-202609/c315/7392"
# )