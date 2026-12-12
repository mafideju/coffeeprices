"""Fase D, script 22: previsão de produção para um mês, com alertas conservadores e o contexto regional.

Uso: python src/22_prever_producao.py [AAAA-MM]
Sem argumento, usa o último mês com todas as variáveis de produção. Lê o modelo de produção gravado pelo script 21
(modelo_producao.joblib e a lista de variáveis do .json, nunca uma lista fixa) e confere o resumo versionado
(modelo_producao_resumo_faseD.csv). O modelo de 13 variáveis da Fase B entra só como referência. Nunca treina e nunca lê o
conjunto de teste. O clima da Bahia vem só do NASA POWER (clima_pontos_bahia.csv). A previsão é indicativa.
"""
import json
import sys

import joblib
import numpy as np
import pandas as pd

import alertas
import clima_bahia
import config

AVISO = ("previsão indicativa: modelo com desempenho modesto (teste com 33 linhas, cerca de 3 janelas independentes); "
         "não é recomendação de compra, venda ou estocagem")
ARQ_CLIMA_BAHIA = config.DADOS_BRUTOS / "clima_pontos_bahia.csv"
PROBA_FASE_C_2026_09 = 0.1638        # RF de 13 variáveis, script 16 (Fase C), para a conferência lado a lado


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def exigir(caminho, script):
    if not caminho.exists():
        parar(f"{caminho.name} não encontrado: rode o script {script}.")
    return caminho


def escolher_mes(dataset, variaveis, argumento):
    completos = dataset.dropna(subset=variaveis)
    if argumento is None:
        return completos["mes"].max()
    try:
        mes = pd.to_datetime(argumento, format="%Y-%m")
    except ValueError:
        parar(f"mês '{argumento}' inválido: use o formato AAAA-MM, por exemplo 2026-09.")
    if mes not in set(dataset["mes"]):
        parar(f"o mês {argumento} não existe no dataset da Fase D ({dataset['mes'].min():%Y-%m} a "
              f"{dataset['mes'].max():%Y-%m}).")
    if mes not in set(completos["mes"]):
        ausentes = dataset.loc[dataset["mes"] == mes, variaveis].isna().any()
        parar(f"o mês {argumento} não tem todas as variáveis do modelo de produção "
              f"(ausentes: {list(ausentes[ausentes].index)}). O último mês completo é {completos['mes'].max():%Y-%m}.")
    return mes


def conferir_resumo(descricao):
    """O resumo versionado tem de ter as mesmas variáveis (na mesma ordem) e os mesmos hiperparâmetros do JSON."""
    resumo = pd.read_csv(exigir(config.TABELAS / "modelo_producao_resumo_faseD.csv", "21"), dtype=str)
    variaveis = resumo[resumo["item"] == "variavel"]["nome"].tolist()
    if variaveis != descricao["variaveis"]:
        parar("modelo_producao_resumo_faseD.csv tem variáveis diferentes das do modelo de produção: rode o script 21.")
    for modelo, params in descricao["hiperparametros"].items():
        linhas = resumo[(resumo["item"] == "hiperparametro") & (resumo["modelo"] == modelo)].set_index("nome")["valor"]
        if {k: str(v) for k, v in params.items()} != linhas.to_dict():
            parar(f"modelo_producao_resumo_faseD.csv tem hiperparâmetros diferentes para {modelo}: rode o script 21.")


def classe(valor):
    return "alta" if valor == 1 else "queda"


def serie_do_ponto(pontos, ponto):
    return pontos[pontos["ponto"] == ponto].set_index("mes")["chuva_mm_dia"].sort_index()


def clima_para_alertas(pontos, mes):
    """Atraso do clima (A4) e, por ponto, z de 3 meses, estação seca e meses da janela (A5); só NASA POWER."""
    atraso = clima_bahia.atraso_clima_bahia(pontos, mes, config.PONTOS_ALERTA_CHUVA)
    z, seca, janela, media = {}, {}, {}, {}
    for ponto in config.PONTOS_ALERTA_CHUVA:
        resultado = clima_bahia.z_chuva_3m(serie_do_ponto(pontos, ponto), mes)
        if resultado is None:
            z[ponto], seca[ponto], janela[ponto], media[ponto] = None, None, None, None
            continue
        z[ponto], media[ponto], seca[ponto], janela[ponto] = resultado
    return atraso, z, seca, janela, media


def contexto_chuva(pontos, mes, z, seca, janela, media):
    """Chuva dos últimos 12 meses em cada ponto contra o normal de 2015 a 2022, z de 3 meses e meses da janela do A5."""
    normal = {}
    for ponto in config.PONTOS_ALERTA_CHUVA:
        serie = serie_do_ponto(pontos, ponto)
        base = serie[(serie.index.year >= config.ANO_CLIMATOLOGIA_INICIO) & (serie.index.year <= config.ANO_CLIMATOLOGIA_FIM)]
        normal[ponto] = base.groupby(base.index.month).mean()
    linhas = []
    for ponto in config.PONTOS_ALERTA_CHUVA:
        serie = serie_do_ponto(pontos, ponto)
        meses = list(pd.date_range(end=mes, periods=12, freq="MS"))
        texto_janela = ";".join(f"{m:%Y-%m}" for m in janela[ponto]) if janela[ponto] else ""
        incompleta = z[ponto] is None and (janela[ponto] is None or media[ponto] is not None)
        for m in meses:
            valor = serie.get(m, np.nan)
            linhas.append({"ponto": ponto, "mes": f"{m:%Y-%m}", "chuva_mm_dia": valor,
                           "normal_2015_2022_mm_dia": normal[ponto].get(m.month, np.nan),
                           "anomalia_mm_dia": valor - normal[ponto].get(m.month, np.nan),
                           "z_3m": z[ponto] if z[ponto] is not None else np.nan,
                           "janela_a5": texto_janela,
                           "situacao_a5": "janela incompleta" if z[ponto] is None and janela[ponto] is None
                           else ("não calculável" if z[ponto] is None else ("estação seca" if seca[ponto] else "calculado"))})
    return pd.DataFrame(linhas)


def contexto_conab(levantamentos, mes):
    t = levantamentos.copy()
    t["data_divulgacao"] = pd.to_datetime(t["data_divulgacao"])
    vigentes = t[t["data_divulgacao"] <= mes + pd.offsets.MonthEnd(0)].sort_values(["data_divulgacao", "safra", "levantamento"])
    if vigentes.empty:
        return pd.DataFrame()
    r = vigentes.iloc[-1]
    anterior = r["prod_arabica_anterior"]
    if pd.isna(anterior):
        mesma = vigentes[(vigentes["safra"] == r["safra"]) & vigentes["prod_arabica_anterior"].notna()]
        anterior = mesma.iloc[-1]["prod_arabica_anterior"] if len(mesma) else np.nan
    bienal = np.sign(r["prod_arabica"] - anterior) if pd.notna(anterior) else np.nan
    return pd.DataFrame([{
        "mes": f"{mes:%Y-%m}", "safra": int(r["safra"]), "levantamento": int(r["levantamento"]),
        "data_divulgacao": f"{r['data_divulgacao']:%Y-%m-%d}",
        "brasil_total_mil_sacas": r["prod_total"], "brasil_arabica_mil_sacas": r["prod_arabica"],
        "brasil_conilon_mil_sacas": r["prod_conilon"], "bahia_total_mil_sacas": r["prod_ba_total"],
        "bahia_arabica_mil_sacas": r["prod_ba_arabica"],
        "bienalidade_arabica": ("positiva" if bienal > 0 else "negativa" if bienal < 0 else "estável") if pd.notna(bienal) else "",
        "fonte": "Conab, levantamentos conferidos (dados públicos)"}])


def main():
    argumento = sys.argv[1] if len(sys.argv) > 1 else None
    descricao = json.loads(exigir(config.MODELO_PRODUCAO_JSON, "21").read_text(encoding="utf-8"))
    variaveis = list(descricao["variaveis"])
    conferir_resumo(descricao)
    dataset = pd.read_csv(exigir(config.ARQ_DATASET_FASE_D, "19"), parse_dates=["mes"])
    faltam = [v for v in variaveis if v not in dataset.columns]
    if faltam:
        parar(f"o dataset da Fase D não tem as variáveis do modelo de produção: {faltam}.")
    mes = escolher_mes(dataset, variaveis, argumento)
    rotulo = f"{mes:%Y-%m}"
    linha = dataset[dataset["mes"] == mes]
    X = linha[variaveis]
    producao = joblib.load(exigir(config.MODELO_PRODUCAO_JOBLIB, "21"))
    if list(producao["variaveis"]) != variaveis:
        parar("modelo_producao.joblib e modelo_producao.json têm variáveis diferentes: rode o script 21.")
    fase_b = joblib.load(exigir(config.DADOS_PROCESSADOS / "modelos_treinados.joblib", "09"))["pipelines"]
    rf, logistica = producao["pipelines"]["rf_classificacao"], producao["pipelines"]["logistica"]
    if mes.year <= config.ANO_FIM_TREINO - 1:
        print(f"AVISO: {rotulo} está no período de treino; a previsão não serve como avaliação.\n")

    p_rf, classe_rf, classe_log = alertas.classes_dos_modelos(rf, logistica, X)
    p_log = float(logistica.predict_proba(X)[0, 1])
    z = alertas.z_producao(rf, X)
    p_base = float(fase_b[config.MODELO_FINAL].predict_proba(linha[config.FEATURES_MODELO])[0, 1])
    classe_base = int(fase_b[config.MODELO_FINAL].predict(linha[config.FEATURES_MODELO])[0])

    pontos = pd.read_csv(exigir(ARQ_CLIMA_BAHIA, "18"), parse_dates=["mes"])
    atraso, z_chuva, seca, janela, media = clima_para_alertas(pontos, mes)
    meses_conab = linha["conab_meses_desde_divulgacao"].iloc[0]
    resultado = alertas.avaliar_alertas(p_rf, classe_rf, classe_log, z, None if pd.isna(meses_conab) else int(meses_conab),
                                        atraso, z_chuva, seca)

    janela_prevista = f"{(mes + pd.DateOffset(months=1)):%Y-%m} a {(mes + pd.DateOffset(months=12)):%Y-%m}"
    previsao = pd.DataFrame([
        {"mes": rotulo, "janela_prevista": janela_prevista, "modelo": "rf_classificacao", "papel": "final (produção)",
         "variaveis": len(variaveis), "classe_prevista": classe(classe_rf), "proba_alta": p_rf, "estado": resultado["estado"],
         "rotulo": "indicativa", "aviso": AVISO},
        {"mes": rotulo, "janela_prevista": janela_prevista, "modelo": "logistica", "papel": "comparação (produção)",
         "variaveis": len(variaveis), "classe_prevista": classe(classe_log), "proba_alta": p_log, "estado": "",
         "rotulo": "indicativa", "aviso": AVISO},
        {"mes": rotulo, "janela_prevista": janela_prevista, "modelo": "rf_classificacao", "papel": "referência (13 variáveis, Fase B)",
         "variaveis": len(config.FEATURES_MODELO), "classe_prevista": classe(classe_base), "proba_alta": p_base, "estado": "",
         "rotulo": "indicativa", "aviso": AVISO},
    ])
    alertas_tabela = pd.DataFrame([{"mes": rotulo, "estado": resultado["estado"], "codigo": a["codigo"], "texto": a["texto"],
                                    "valor": a["valor"], "muda_estado": a["muda_estado"]} for a in resultado["alertas"]],
                                  columns=["mes", "estado", "codigo", "texto", "valor", "muda_estado"])
    escala = rf.named_steps["padronizar"]
    drift = pd.DataFrame({"mes": rotulo, "variavel": variaveis, "valor": X.iloc[0].to_numpy(dtype=float),
                          "media_treino": escala.mean_, "desvio_treino": escala.scale_, "z": [z[v] for v in variaveis],
                          "limite_z": config.LIMITE_DRIFT_Z})
    drift["alerta"] = np.where(drift["z"].abs() > config.LIMITE_DRIFT_Z, "ALERTA", "ok")

    levantamentos = pd.read_csv(exigir(config.ARQ_CONAB_LEVANTAMENTOS, "17"))
    conab = contexto_conab(levantamentos, mes)
    chuva = contexto_chuva(pontos, mes, z_chuva, seca, janela, media)

    saidas = {f"previsao_producao_{rotulo}.csv": previsao, f"alertas_{rotulo}.csv": alertas_tabela,
              f"monitoramento_drift_producao_{rotulo}.csv": drift, f"contexto_conab_{rotulo}.csv": conab,
              f"contexto_chuva_bahia_{rotulo}.csv": chuva}
    for nome, tabela in saidas.items():
        tabela.to_csv(config.TABELAS / nome, index=False, lineterminator="\n")

    print(f"PREVISÃO DE PRODUÇÃO para {rotulo} (janela prevista: {janela_prevista}); {AVISO}.")
    print(f"Modelo de produção: variante {descricao['variante']}, {len(variaveis)} variáveis.\n")
    print(previsao[["modelo", "papel", "variaveis", "classe_prevista", "proba_alta"]].round(4).to_string(index=False))
    print(f"\nESTADO DO MÊS: {resultado['estado']} (limiares {config.LIMIAR_QUEDA:.2f} e {config.LIMIAR_ALTA:.2f}).")
    print("Alertas:" if resultado["alertas"] else "Alertas: nenhum.")
    for a in resultado["alertas"]:
        print(f"  {a['codigo']}{' (muda o estado)' if a['muda_estado'] else ''}: {a['texto']}")
    print("\nA5 por ponto (janela de 3 meses que termina no último mês com dado, só NASA POWER):")
    for ponto in config.PONTOS_ALERTA_CHUVA:
        meses_janela = ", ".join(f"{m:%Y-%m}" for m in janela[ponto]) if janela[ponto] else "janela incompleta"
        valor = "sem z" if z_chuva[ponto] is None else f"z = {z_chuva[ponto]:.2f}"
        print(f"  {ponto}: meses {meses_janela}; {valor}")
    print(f"Atraso do clima da Bahia: {atraso} meses; idade do levantamento da Conab: {meses_conab} meses.")
    print(f"\nMonitoramento de drift (|z| > {config.LIMITE_DRIFT_Z} gera alerta), variáveis de produção:")
    print(drift[["variavel", "valor", "z", "alerta"]].round(4).to_string(index=False))
    if rotulo == "2026-09":
        print(f"\nLado a lado em 2026-09: Fase C (RF de 13 variáveis) probabilidade de alta {p_base:.4f} "
              f"(esperado {PROBA_FASE_C_2026_09:.4f}); produção (RF de {len(variaveis)} variáveis) {p_rf:.4f}.")
        if abs(round(p_base, 4) - PROBA_FASE_C_2026_09) > 1e-4:
            parar("a previsão de referência de 13 variáveis difere da Fase C. Nada mais foi conferido.")
    print(f"\nGravados em {config.TABELAS.name}: " + ", ".join(saidas))


if __name__ == "__main__":
    main()
