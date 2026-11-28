"""Análise de erros do Random Forest de classificação (e da logística, para comparação) no teste.

Só lê previsoes_teste_proba.csv (gerado pelo 12): não carrega modelo e não treina nada.
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import config

MODELOS = [config.MODELO_FINAL, config.MODELO_COMPARACAO]
TIPOS = ["VP", "VN", "FP", "FN"]
ESPERADO_RF = {"VP": 15, "VN": 4, "FP": 6, "FN": 8}


def tipo_do_mes(real, previsto):
    if real == 1:
        return "VP" if previsto == 1 else "FN"
    return "FP" if previsto == 1 else "VN"


def montar_registro(prev, modelo):
    """Uma linha por mês do teste: real, previsto, probabilidade de alta, alvo_acum_12m e tipo."""
    reg = pd.DataFrame({
        "mes": prev["mes"],
        "ano": prev["mes"].dt.year,
        "real": prev["alvo_alta"].astype(int),
        "previsto": prev[f"previsto_{modelo}"].astype(int),
        "proba_alta": prev[f"proba_alta_{modelo}"],
        "alvo_acum_12m": prev["alvo_acum_12m"],
    })
    reg["tipo"] = [tipo_do_mes(r, p) for r, p in zip(reg["real"], reg["previsto"])]
    return reg


def resumir(reg, modelo):
    """Contagem por ano e tipo (ERRO = FP + FN). Em FP e FN: média e máximo de alvo_acum_12m; em ERRO só o máximo
    em valor absoluto, porque FP (queda real) e FN (alta real) têm sinais opostos e a média misturada engana."""
    linhas = []
    for ano in [2023, 2024, 2025, "todos"]:
        parte = reg if ano == "todos" else reg[reg["ano"] == ano]
        for tipo in TIPOS + ["ERRO"]:
            g = parte[parte["tipo"].isin(["FP", "FN"])] if tipo == "ERRO" else parte[parte["tipo"] == tipo]
            erro = tipo in ("FP", "FN", "ERRO") and len(g) > 0
            linhas.append({
                "modelo": modelo, "ano": ano, "tipo": tipo, "n_meses": len(g),
                "media_alvo_acum_12m": g["alvo_acum_12m"].mean() if erro else np.nan,
                "max_alvo_acum_12m": g["alvo_acum_12m"].max() if erro else np.nan,
                "max_abs_alvo_acum_12m": g["alvo_acum_12m"].abs().max() if erro else np.nan,
            })
    return linhas


def figura(reg):
    """Série real de alvo_acum_12m com os meses marcados como acerto, FP e FN do RF."""
    fig, eixo = plt.subplots(figsize=(12, 5.5))
    eixo.plot(reg["mes"], reg["alvo_acum_12m"], color="black", linewidth=1.5, zorder=1)
    eixo.axhline(0, color="gray", linewidth=0.8, linestyle="--")
    estilos = [("acerto (VP ou VN)", reg["tipo"].isin(["VP", "VN"]), "#2ca02c", "o"),
               ("FP: previu alta, houve queda", reg["tipo"] == "FP", "#d62728", "X"),
               ("FN: previu queda, houve alta", reg["tipo"] == "FN", "#ff7f0e", "v")]
    for rotulo, mascara, cor, marca in estilos:
        g = reg[mascara]
        eixo.scatter(g["mes"], g["alvo_acum_12m"], color=cor, marker=marca, s=70, zorder=3,
                     label=f"{rotulo} ({len(g)})", edgecolor="black", linewidth=0.5)
    eixo.set_ylabel("variação acumulada do IPCA do café nos 12 meses seguintes (%)")
    eixo.set_title(f"Erros do {config.MODELO_FINAL} no teste, mês a mês - {config.AVISO_TESTE}", fontsize=10)
    eixo.legend(fontsize=9, loc="upper right")
    fig.tight_layout()
    fig.savefig(config.FIGURAS / "15_erros_rf_no_tempo.png", dpi=150)
    plt.close(fig)


def main():
    caminho = config.TABELAS / "previsoes_teste_proba.csv"
    if not caminho.exists():
        sys.exit(f"{caminho.name} não encontrado: rode o script 12.")
    prev = pd.read_csv(caminho, parse_dates=["mes"])
    print(f"Previsões do teste: {len(prev)} meses ({prev['mes'].min():%Y-%m} a {prev['mes'].max():%Y-%m})")
    print(f"AVISO: {config.AVISO_TESTE}\n")

    registros = {m: montar_registro(prev, m) for m in MODELOS}
    rf = registros[config.MODELO_FINAL]

    contagem = rf["tipo"].value_counts().reindex(TIPOS, fill_value=0).to_dict()
    if contagem != ESPERADO_RF:
        print(f"ERRO: contagem do RF {contagem} difere da matriz do T004 {ESPERADO_RF}")
        sys.exit(1)
    erros_por_ano = rf[rf["tipo"].isin(["FP", "FN"])].groupby("ano").size()
    if int(erros_por_ano.sum()) != 14:
        print(f"ERRO: o RF deveria ter 14 erros e tem {int(erros_por_ano.sum())}")
        sys.exit(1)

    resumo = pd.DataFrame([l for m in MODELOS for l in resumir(registros[m], m)])
    rf.to_csv(config.TABELAS / "erros_rf_classificacao.csv", index=False)
    resumo.to_csv(config.TABELAS / "erros_resumo.csv", index=False)
    figura(rf)

    print(f"Conferência OK: RF com VP {contagem['VP']}, VN {contagem['VN']}, FP {contagem['FP']}, "
          f"FN {contagem['FN']} (iguais à matriz do T004); 14 erros no total.\n")
    print(f"Meses do {config.MODELO_FINAL} (um por linha):")
    print(rf.round({"proba_alta": 4, "alvo_acum_12m": 4}).to_string(index=False))
    for modelo in MODELOS:
        print(f"\nResumo por ano e tipo de erro - {modelo} (média e máximo de alvo_acum_12m nos meses errados):")
        tabela = resumo[(resumo["modelo"] == modelo)].drop(columns="modelo")
        print(tabela.round(2).fillna("").to_string(index=False))
    print(f"\nGravados: erros_rf_classificacao.csv ({len(rf)} linhas) e erros_resumo.csv ({len(resumo)} linhas)")
    print(f"Figura: {config.FIGURAS / '15_erros_rf_no_tempo.png'}")


if __name__ == "__main__":
    main()
