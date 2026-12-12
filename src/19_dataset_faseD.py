"""Fase D, script 19: dataset_mensal_faseD.csv = dataset_mensal.csv (intacto) mais as variáveis novas da Conab e do clima da Bahia.

Colunas novas: conab_var_prod_total e conab_bienal_arabica (regra as-of), chuva_anom_ba_l3 e chuva_anom_ba_l6 (média simples de
DOM_BASILIO e PIATA com skipna=False, anomalia contra a média do mês em 2015 a 2022, defasagem de 3 e 6 meses) e as 4 auxiliares
da Conab (nunca entram em modelo). Ausente continua ausente: nada é preenchido. Só grava o nome novo, nunca dataset_mensal.csv.
"""
import sys

import pandas as pd

import clima_bahia
import conab_asof
import config

ARQ_ORIGINAL = config.DADOS_PROCESSADOS / "dataset_mensal.csv"
ARQ_CLIMA_BAHIA = config.DADOS_BRUTOS / "clima_pontos_bahia.csv"
COLUNAS_NOVAS = ["conab_var_prod_total", "conab_bienal_arabica", "chuva_anom_ba_l3", "chuva_anom_ba_l6"]


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def chuva_anomalia_ba(meses):
    """chuva_anom_ba_l3 e chuva_anom_ba_l6 para os meses dados, pela ordem de operações do script 06 (decisão D2)."""
    pontos = pd.read_csv(ARQ_CLIMA_BAHIA, parse_dates=["mes"])
    media = clima_bahia.media_pontos(pontos, config.PONTOS_ALERTA_CHUVA)
    anomalia = clima_bahia.anomalia_mensal(media, config.ANO_CLIMATOLOGIA_FIM)
    saida = pd.DataFrame({"mes": pd.to_datetime(meses)})
    for lag in (3, 6):
        defasada = clima_bahia.defasar(anomalia, lag)
        saida[f"chuva_anom_ba_l{lag}"] = saida["mes"].map(defasada)
    return saida


def montar():
    original = pd.read_csv(ARQ_ORIGINAL, parse_dates=["mes"], float_precision="round_trip")
    if config.ARQ_CONAB_LEVANTAMENTOS.exists() is False:
        parar(f"{config.ARQ_CONAB_LEVANTAMENTOS.name} não existe")
    levantamentos = pd.read_csv(config.ARQ_CONAB_LEVANTAMENTOS)
    try:
        conab = conab_asof.variaveis_conab(original["mes"], levantamentos)
    except ValueError as erro:
        parar(str(erro))
    clima = chuva_anomalia_ba(original["mes"])
    novo = original.copy()
    for tabela in (conab, clima):
        extra = tabela.drop(columns="mes")
        if not tabela["mes"].equals(original["mes"]):
            parar("os meses das variáveis novas não coincidem com os do dataset original")
        for coluna in extra.columns:
            novo[coluna] = extra[coluna].to_numpy()
    return original, novo


def conferir(original, novo):
    if len(novo) != len(original) or not novo["mes"].equals(original["mes"]):
        parar("as linhas do dataset novo diferem das do original")
    if not novo[list(original.columns)].equals(original):
        parar("colunas antigas do dataset novo diferem do original")
    print(f"Linhas: {len(novo)} ({novo['mes'].min():%Y-%m} a {novo['mes'].max():%Y-%m}); "
          f"as {len(original.columns)} colunas antigas são idênticas às de dataset_mensal.csv.")
    # SC-D04: nenhum mês usa levantamento divulgado depois dele
    depois = novo[pd.to_datetime(novo["conab_data_divulgacao_ref"]) > novo["mes"] + pd.offsets.MonthEnd(0)]
    if len(depois):
        parar(f"{len(depois)} meses usam levantamento da Conab divulgado depois deles")
    print("SC-D04: para todo mês, conab_data_divulgacao_ref <= último dia do mês.")
    proibidas = set(config.COLUNAS_AUXILIARES_CONAB)
    for nome, lista in [("FEATURES_MODELO", config.FEATURES_MODELO), ("FEATURES_PRODUCAO_BASE", config.FEATURES_PRODUCAO_BASE),
                        *[(f"variante {v}", l) for v, l in config.VARIANTES_BLOCOS.items()]]:
        if proibidas & set(lista):
            parar(f"coluna auxiliar da Conab em {nome}")
    print("As 4 colunas auxiliares da Conab não estão em nenhuma lista de variáveis.")


def imprimir_ausentes(novo):
    print("\nAusentes nas colunas novas (nada é preenchido):")
    for coluna in COLUNAS_NOVAS + config.COLUNAS_AUXILIARES_CONAB:
        ausentes = novo[novo[coluna].isna()]
        meses = ", ".join(f"{m:%Y-%m}" for m in ausentes["mes"])
        print(f"  {coluna:30s} {len(ausentes):3d}" + (f"  ({meses})" if len(ausentes) else ""))
        treino = ausentes[ausentes["periodo"] == "treino"]
        if len(treino):
            print(f"      dentro do período de treino: {len(treino)} meses")


def main():
    original, novo = montar()
    conferir(original, novo)
    imprimir_ausentes(novo)
    destino = config.ARQ_DATASET_FASE_D
    if destino.name == ARQ_ORIGINAL.name:
        parar("o destino não pode ser dataset_mensal.csv")
    novo.to_csv(destino, index=False)
    # comparação pelo texto das células: a leitura numérica padrão do pandas não é exata no último dígito
    lido = pd.read_csv(destino, dtype=str)
    bruto = pd.read_csv(ARQ_ORIGINAL, dtype=str)
    lido = lido[list(bruto.columns)]
    if (lido.fillna("<ausente>").to_numpy(dtype=object) != bruto.fillna("<ausente>").to_numpy(dtype=object)).any():
        parar("depois de gravar, as colunas antigas deixaram de ser idênticas às do original")
    print(f"\nGravado: {destino.name} ({len(novo)} linhas, {len(novo.columns)} colunas).")
    print("Coluna a coluna (resumo):")
    print(novo[COLUNAS_NOVAS].describe().T[["count", "mean", "min", "max"]].round(4).to_string())


if __name__ == "__main__":
    main()
