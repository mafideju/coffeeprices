"""Diagnóstico de overfitting: métrica de cada modelo no treino, na validação cruzada e no teste.

Não retreina nada com configuração nova: usa os pipelines finais da Fase B e, na validação cruzada,
refaz as previsões com a configuração já escolhida (funções do 09, nunca o main()).
"""
import ast
import importlib
import sys

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score,
                             mean_absolute_error, mean_squared_error)
from sklearn.model_selection import TimeSeriesSplit

import config

treinar = importlib.import_module("09_treinar_modelos")

CLASSIFICACAO = ["baseline_maioria", "baseline_persistencia_sinal", "logistica", "rf_classificacao"]
REGRESSAO = ["baseline_media", "baseline_persistencia", "ridge", "rf_regressao"]
TOLERANCIA_CV = 1e-9


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def metricas_classificacao(y, p):
    return {"macro_f1": f1_score(y, p, average="macro", labels=[0, 1], zero_division=0),
            "acuracia_balanceada": balanced_accuracy_score(y, p),
            "acuracia": accuracy_score(y, p)}


def metricas_regressao(y, p):
    return {"rmse": float(np.sqrt(mean_squared_error(y, p))), "mae": mean_absolute_error(y, p)}


def prever_baselines(base, df):
    """Previsões dos baselines com os valores calculados no treino (como o 10)."""
    return {
        "baseline_maioria": np.full(len(df), base["classe_majoritaria"]),
        "baseline_persistencia_sinal": (df["acum12_passado"] > 0).astype(int).to_numpy(),
        "baseline_media": np.full(len(df), base["media_alvo"]),
        "baseline_persistencia": df["acum12_passado"].to_numpy(),
    }


def prever_modelos(pipes, base, df):
    """Previsão de cada um dos 8 modelos congelados em um conjunto (treino ou teste)."""
    prev = prever_baselines(base, df)
    for modelo in ("logistica", "rf_classificacao", "ridge", "rf_regressao"):
        prev[modelo] = pipes[modelo].predict(df[config.FEATURES_MODELO])
    return prev


def metricas_do_conjunto(prev, df):
    """{modelo: {metrica: valor}} para os 8 modelos em um conjunto."""
    saida = {}
    for modelo in CLASSIFICACAO:
        saida[modelo] = metricas_classificacao(df["alvo_alta"].astype(int), prev[modelo])
    for modelo in REGRESSAO:
        saida[modelo] = metricas_regressao(df["alvo_acum_12m"], prev[modelo])
    return saida


def prever_validacao_cruzada(treino, divisoes, escolhidas):
    """Previsões agrupadas das 3 dobras (configuração escolhida; baselines com o treino de cada dobra)."""
    reais_c, reais_r = [], []
    prev = {m: [] for m in CLASSIFICACAO + REGRESSAO}
    for idx_treino, idx_val in divisoes:
        t, v = treino.iloc[idx_treino], treino.iloc[idx_val]
        reais_c += list(v["alvo_alta"].astype(int))
        reais_r += list(v["alvo_acum_12m"])
        base = {"classe_majoritaria": int(t["alvo_alta"].mean() >= 0.5),
                "media_alvo": float(t["alvo_acum_12m"].mean())}
        for modelo, p in prever_baselines(base, v).items():
            prev[modelo] += list(p)
        for modelo, params in escolhidas.items():
            alvo = "alvo_alta" if modelo in CLASSIFICACAO else "alvo_acum_12m"
            pipe = treinar.criar_pipeline(modelo, params)
            pipe.fit(t[config.FEATURES_MODELO], t[alvo])
            prev[modelo] += list(pipe.predict(v[config.FEATURES_MODELO]))
    saida = {}
    for modelo in CLASSIFICACAO:
        saida[modelo] = metricas_classificacao(reais_c, prev[modelo])
    for modelo in REGRESSAO:
        saida[modelo] = metricas_regressao(reais_r, prev[modelo])
    return saida


def conferir_validacao_cruzada(cv):
    """Condição C2: macro-F1 e RMSE refeitos têm de bater com validacao_cruzada.csv; senão, para."""
    esperado = pd.read_csv(config.TABELAS / "validacao_cruzada.csv")
    esperado = esperado[(esperado["escolhida"] == "sim") | (esperado["escolhida"] == "baseline")]
    esperado = esperado.set_index("modelo")["nota"]
    print("Conferência da validação cruzada (refeito contra validacao_cruzada.csv):")
    for modelo in CLASSIFICACAO + REGRESSAO:
        chave = "macro_f1" if modelo in CLASSIFICACAO else "rmse"
        refeito, gravado = cv[modelo][chave], float(esperado[modelo])
        ok = abs(refeito - gravado) <= TOLERANCIA_CV
        print(f"  {modelo:28s} {chave:8s} refeito {refeito:.4f} | arquivo {gravado:.4f} | {'OK' if ok else 'DIVERGE'}")
        if not ok:
            parar(f"{modelo}: {chave} refeito ({refeito:.6f}) difere de validacao_cruzada.csv ({gravado:.6f}). "
                  "Nada foi gravado.")
    print()


def montar_tabela(treino_m, cv_m, teste_m):
    linhas = []
    for tarefa, modelos, metricas, melhor in [
        ("classificacao", CLASSIFICACAO, ["macro_f1", "acuracia_balanceada", "acuracia"], "maior"),
        ("regressao", REGRESSAO, ["rmse", "mae"], "menor"),
    ]:
        for modelo in modelos:
            for metrica in metricas:
                tr, cv, te = treino_m[modelo][metrica], cv_m[modelo][metrica], teste_m[modelo][metrica]
                linhas.append({"tarefa": tarefa, "modelo": modelo, "metrica": metrica, "melhor": melhor,
                               "treino": tr, "validacao_cruzada": cv, "teste": te,
                               "diferenca_treino_menos_teste": tr - te})
    return pd.DataFrame(linhas)


def figura(tabela):
    """Barras agrupadas (treino, validação cruzada, teste): macro-F1 e RMSE."""
    fig, eixos = plt.subplots(1, 2, figsize=(14, 5.5))
    cores = {"treino": "#2ca02c", "validacao_cruzada": "#ff7f0e", "teste": "#1f77b4"}
    rotulos = {"treino": "treino (72)", "validacao_cruzada": "validação cruzada", "teste": "teste (33)"}
    for eixo, metrica, titulo in [(eixos[0], "macro_f1", "Classificação: macro-F1 (maior é melhor)"),
                                  (eixos[1], "rmse", "Regressão: RMSE em p.p. (menor é melhor)")]:
        g = tabela[tabela["metrica"] == metrica].set_index("modelo")
        x = np.arange(len(g))
        for i, etapa in enumerate(["treino", "validacao_cruzada", "teste"]):
            barras = eixo.bar(x + (i - 1) * 0.27, g[etapa], 0.27, color=cores[etapa], label=rotulos[etapa])
            for b, v in zip(barras, g[etapa]):
                eixo.text(b.get_x() + b.get_width() / 2, v, f"{v:.2f}", ha="center", va="bottom", fontsize=7)
        eixo.set_xticks(x, g.index, rotation=20, fontsize=8)
        eixo.set_title(titulo, fontsize=10)
        eixo.legend(fontsize=8)
    fig.suptitle(f"Diagnóstico de overfitting: treino, validação cruzada e teste - {config.AVISO_TESTE}",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(config.FIGURAS / "14_treino_cv_teste.png", dpi=150)
    plt.close(fig)


def main():
    treino = pd.read_csv(config.DADOS_PROCESSADOS / "modelagem_treino.csv", parse_dates=["mes"])
    teste = pd.read_csv(config.DADOS_PROCESSADOS / "modelagem_teste.csv", parse_dates=["mes"])
    if (len(treino), len(teste)) != tuple(config.TAMANHOS_ESPERADOS):
        parar(f"tamanhos {len(treino)} e {len(teste)}; esperado {config.TAMANHOS_ESPERADOS}")
    salvo = joblib.load(config.DADOS_PROCESSADOS / "modelos_treinados.joblib")
    pipes, base = salvo["pipelines"], salvo["baselines"]

    escolhidas = pd.read_csv(config.TABELAS / "hiperparametros_escolhidos.csv")
    escolhidas = {r["modelo"]: ast.literal_eval(r["hiperparametros"]) for _, r in escolhidas.iterrows()}
    divisoes = list(TimeSeriesSplit(n_splits=config.N_SPLITS_CV, test_size=config.TAMANHO_VALIDACAO_CV,
                                    gap=config.GAP_MESES).split(treino))

    cv_m = prever_validacao_cruzada(treino, divisoes, escolhidas)
    conferir_validacao_cruzada(cv_m)

    treino_m = metricas_do_conjunto(prever_modelos(pipes, base, treino), treino)
    teste_m = metricas_do_conjunto(prever_modelos(pipes, base, teste), teste)
    tabela = montar_tabela(treino_m, cv_m, teste_m)

    tabela.to_csv(config.TABELAS / "diagnostico_treino_cv_teste.csv", index=False)
    figura(tabela)

    print(f"AVISO: {config.AVISO_TESTE}")
    print("Diagnóstico treino x validação cruzada x teste (diferença = treino menos teste):")
    print(tabela.round(4).to_string(index=False))
    print(f"\nGravados: diagnostico_treino_cv_teste.csv ({len(tabela)} linhas) em {config.TABELAS}")
    print(f"Figura: {config.FIGURAS / '14_treino_cv_teste.png'}")


if __name__ == "__main__":
    main()
