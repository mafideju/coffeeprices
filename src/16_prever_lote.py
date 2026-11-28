"""Previsão em lote de um mês e controle simples de drift (mudança nos dados).

Uso: python src\16_prever_lote.py [AAAA-MM]
Sem argumento, usa o último mês com as 13 variáveis completas. Usa os modelos congelados da Fase B
(Random Forest de classificação como modelo final, logística para comparação); não treina nada.
As previsões são indicativas: o resultado real do período previsto ainda não existe.
"""
import sys

import joblib
import numpy as np
import pandas as pd

import config

AVISO = ("previsão indicativa: modelo com desempenho modesto (teste com 33 linhas, cerca de 3 janelas "
         "independentes); não é recomendação de compra, venda ou estocagem")


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def escolher_mes(df, argumento):
    completos = df.dropna(subset=config.FEATURES_MODELO)
    if argumento is None:
        return completos["mes"].max()
    try:
        mes = pd.to_datetime(argumento, format="%Y-%m")
    except ValueError:
        parar(f"mês '{argumento}' inválido: use o formato AAAA-MM, por exemplo 2026-09.")
    if mes not in set(df["mes"]):
        parar(f"o mês {argumento} não existe no dataset ({df['mes'].min():%Y-%m} a {df['mes'].max():%Y-%m}). "
              "Atualizar os dados exigiria recoletar e mudaria os números do relatório (README, seção Reprodução).")
    if mes not in set(completos["mes"]):
        ausentes = df.loc[df["mes"] == mes, config.FEATURES_MODELO].isna().any()
        parar(f"o mês {argumento} não tem as 13 variáveis do modelo (ausentes: {list(ausentes[ausentes].index)}). "
              f"O último mês completo é {completos['mes'].max():%Y-%m}.")
    return mes


def classe(valor):
    return "alta" if valor == 1 else "queda"


def main():
    df = pd.read_csv(config.DADOS_PROCESSADOS / "dataset_mensal.csv", parse_dates=["mes"])
    mes = escolher_mes(df, sys.argv[1] if len(sys.argv) > 1 else None)
    rotulo = f"{mes:%Y-%m}"
    linha = df[df["mes"] == mes]
    X = linha[config.FEATURES_MODELO]
    salvo = joblib.load(config.DADOS_PROCESSADOS / "modelos_treinados.joblib")
    pipes = salvo["pipelines"]
    if mes.year <= config.ANO_FIM_TREINO - 1:
        print(f"AVISO: {rotulo} está no período de treino; a previsão não serve como avaliação.\n")

    janela = f"{(mes + pd.DateOffset(months=1)):%Y-%m} a {(mes + pd.DateOffset(months=12)):%Y-%m}"
    previsoes = []
    for papel, modelo in [("final", config.MODELO_FINAL), ("comparacao", config.MODELO_COMPARACAO)]:
        pipe = pipes[modelo]
        if list(pipe.named_steps["modelo"].classes_) != [0, 1]:
            parar(f"{modelo}: classes_ diferente de [0, 1]")
        previsto = int(pipe.predict(X)[0])
        previsoes.append({"mes": rotulo, "janela_prevista": janela, "modelo": modelo, "papel": papel,
                          "classe_prevista": classe(previsto), "previsto": previsto,
                          "proba_alta": float(pipe.predict_proba(X)[0, 1]),
                          "rotulo": "indicativa", "aviso": AVISO})
    previsoes = pd.DataFrame(previsoes)

    # Drift: z-score em relação à média e ao desvio (populacional) do treino, guardados no StandardScaler
    escala = pipes[config.MODELO_FINAL].named_steps["padronizar"]
    valores = X.iloc[0].to_numpy(dtype=float)
    z = (valores - escala.mean_) / escala.scale_
    drift = pd.DataFrame({"mes": rotulo, "variavel": config.FEATURES_MODELO, "valor": valores,
                          "media_treino": escala.mean_, "desvio_treino": escala.scale_, "z": z,
                          "limite_z": config.LIMITE_DRIFT_Z,
                          "alerta": np.where(np.abs(z) > config.LIMITE_DRIFT_Z, "ALERTA", "ok")})

    concordancia = conferir_com_script_11(rotulo, previsoes)

    previsoes.to_csv(config.TABELAS / f"previsao_lote_{rotulo}.csv", index=False)
    drift.to_csv(config.TABELAS / f"monitoramento_drift_{rotulo}.csv", index=False)

    print(f"PREVISÃO EM LOTE para {rotulo} (janela prevista: {janela}); {AVISO}.\n")
    print(previsoes[["modelo", "papel", "classe_prevista", "proba_alta"]].round(4).to_string(index=False))
    print(f"\nMonitoramento de drift (|z| > {config.LIMITE_DRIFT_Z} gera alerta):")
    print(drift[["variavel", "valor", "media_treino", "desvio_treino", "z", "alerta"]].round(4).to_string(index=False))
    n_alertas = int((drift["alerta"] == "ALERTA").sum())
    print(f"\nAlertas de drift: {n_alertas} de {len(drift)} variáveis"
          + (f" ({', '.join(drift.loc[drift['alerta'] == 'ALERTA', 'variavel'])})" if n_alertas else "")
          + f"; maior |z| = {drift['z'].abs().max():.2f} ({drift.loc[drift['z'].abs().idxmax(), 'variavel']}).")
    if concordancia:
        print(concordancia)
    print(f"\nGravados: previsao_lote_{rotulo}.csv e monitoramento_drift_{rotulo}.csv em {config.TABELAS}")


def conferir_com_script_11(rotulo, previsoes):
    """Para 2026-09, a classe prevista tem de ser a mesma do script 11 (mesmo modelo, mesmo mês)."""
    caminho = config.TABELAS / "previsao_ilustrativa_2026-09.csv"
    if rotulo != "2026-09" or not caminho.exists():
        return ""
    ilustrativa = pd.read_csv(caminho).set_index("modelo")["previsao"]
    for _, p in previsoes.iterrows():
        if int(ilustrativa[p["modelo"]]) != p["previsto"]:
            parar(f"{p['modelo']}: classe {p['previsto']} difere da previsao_ilustrativa_2026-09.csv "
                  f"({int(ilustrativa[p['modelo']])}). Nada foi gravado.")
    return ("Conferência com o script 11 (previsao_ilustrativa_2026-09.csv): RF e logística com a mesma "
            "classe prevista.")


if __name__ == "__main__":
    main()
