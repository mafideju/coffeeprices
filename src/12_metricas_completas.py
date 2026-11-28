"""Métricas completas dos 4 modelos de classificação no teste (acurácia, precisão, recall, F1, AUC-ROC).

Só lê os modelos congelados da Fase B: nada é treinado e nenhuma decisão de modelagem muda.
"""
import sys

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score,
                             precision_recall_fscore_support, roc_auc_score, roc_curve)

import config

RESSALVA = ("A acurácia simples engana neste teste, que tem cerca de 70% de alta: o baseline que sempre "
            "prevê alta tem acurácia 0,6970 e não acerta nenhuma queda.")
NOTA = "As métricas complementares não mudam nenhuma decisão de modelagem."
MODELOS_COM_PROBA = ["logistica", "rf_classificacao"]


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def main():
    teste = pd.read_csv(config.DADOS_PROCESSADOS / "modelagem_teste.csv", parse_dates=["mes"])
    if len(teste) != config.TAMANHOS_ESPERADOS[1]:
        parar(f"o teste deveria ter {config.TAMANHOS_ESPERADOS[1]} linhas e tem {len(teste)}")
    salvo = joblib.load(config.DADOS_PROCESSADOS / "modelos_treinados.joblib")
    pipes, base = salvo["pipelines"], salvo["baselines"]
    X, y = teste[config.FEATURES_MODELO], teste["alvo_alta"].astype(int)
    print(f"Teste: {len(teste)} linhas ({teste['mes'].min():%Y-%m} a {teste['mes'].max():%Y-%m})")
    print(f"AVISO: {config.AVISO_TESTE}\n")

    for modelo in MODELOS_COM_PROBA:
        classes = list(pipes[modelo].named_steps["modelo"].classes_)
        if classes != [0, 1]:
            parar(f"{modelo}: classes_ = {classes}, esperado [0, 1]")

    previsto = {
        "baseline_maioria": np.full(len(teste), base["classe_majoritaria"]),
        "baseline_persistencia_sinal": (teste["acum12_passado"] > 0).astype(int).to_numpy(),
        "logistica": pipes["logistica"].predict(X),
        "rf_classificacao": pipes["rf_classificacao"].predict(X),
    }
    proba = {m: pipes[m].predict_proba(X)[:, 1] for m in MODELOS_COM_PROBA}

    linhas = []
    for modelo, p in previsto.items():
        vn, fp, fn, vp = confusion_matrix(y, p, labels=[0, 1]).ravel()
        prec, rec, f1, _ = precision_recall_fscore_support(y, p, labels=[0, 1], zero_division=0)
        linhas.append({
            "modelo": modelo,
            "acuracia": accuracy_score(y, p),
            "precisao_alta": prec[1], "recall_alta": rec[1], "f1_alta": f1[1],
            "precisao_queda": prec[0], "recall_queda": rec[0], "f1_queda": f1[0],
            "macro_f1": f1_score(y, p, average="macro", labels=[0, 1], zero_division=0),
            "acuracia_balanceada": balanced_accuracy_score(y, p),
            "VN": vn, "FP": fp, "FN": fn, "VP": vp,
            "auc_roc": roc_auc_score(y, proba[modelo]) if modelo in proba else "n/d",
            "n_teste": len(teste),
            "aviso": config.AVISO_TESTE,
        })
    completa = pd.DataFrame(linhas)

    conferir(completa)

    completa.to_csv(config.TABELAS / "metricas_classificacao_completas.csv", index=False)
    saida = teste[["mes", "alvo_alta", "alvo_acum_12m"]].copy()
    for modelo in MODELOS_COM_PROBA:
        saida[f"previsto_{modelo}"] = previsto[modelo]
        saida[f"proba_alta_{modelo}"] = proba[modelo]
    saida.to_csv(config.TABELAS / "previsoes_teste_proba.csv", index=False)
    figura_roc(y, proba, completa)

    print("Métricas completas no teste (classe alta = 1, queda = 0):")
    mostrar = completa.drop(columns=["aviso", "n_teste"]).set_index("modelo")
    mostrar = mostrar.apply(lambda col: col.map(lambda v: f"{v:.4f}" if isinstance(v, float) else str(v)))
    print(mostrar.T.to_string())
    print(f"\n{RESSALVA}")
    print(NOTA)
    print(f"\nGravados: metricas_classificacao_completas.csv, previsoes_teste_proba.csv em {config.TABELAS}")
    print(f"Figura: {config.FIGURAS / '13_curvas_roc.png'}")


def conferir(completa):
    """Para com erro se algo divergir da Fase B (matrizes e métricas) ou dos valores esperados."""
    fase_b = pd.read_csv(config.TABELAS / "metricas_classificacao.csv").set_index("modelo")
    tol = config.TOLERANCIA_REPRODUCAO
    for _, r in completa.iterrows():
        b = fase_b.loc[r["modelo"]]
        for col in ["VN", "FP", "FN", "VP"]:
            if int(r[col]) != int(b[col]):
                parar(f"{r['modelo']}: {col} = {r[col]} difere da Fase B ({b[col]})")
        for col in ["macro_f1", "acuracia_balanceada"]:
            if abs(r[col] - b[col]) > tol:
                parar(f"{r['modelo']}: {col} = {r[col]:.6f} difere da Fase B ({b[col]:.6f})")
        acc, f1_alta = config.ACURACIA_E_F1_ESPERADOS[r["modelo"]]
        if abs(r["acuracia"] - acc) > tol or abs(r["f1_alta"] - f1_alta) > tol:
            parar(f"{r['modelo']}: acurácia {r['acuracia']:.4f} / F1 alta {r['f1_alta']:.4f} "
                  f"diferem do esperado ({acc:.4f} / {f1_alta:.4f})")
    print("Conferência OK: matrizes e métricas iguais à Fase B; acurácia e F1 da alta dentro de "
          f"{tol:g} do esperado.\n")


def figura_roc(y, proba, completa):
    """Curva ROC da logística e do Random Forest no teste."""
    auc = completa.set_index("modelo")["auc_roc"]
    fig, eixo = plt.subplots(figsize=(7, 6.5))
    for modelo, cor in [("logistica", "#1f77b4"), ("rf_classificacao", "#d62728")]:
        fpr, tpr, _ = roc_curve(y, proba[modelo])
        eixo.plot(fpr, tpr, color=cor, linewidth=2, label=f"{modelo} (AUC = {auc[modelo]:.3f})")
    eixo.plot([0, 1], [0, 1], color="gray", linestyle="--", label="acaso (AUC = 0.500)")
    eixo.set_xlabel("taxa de falsos positivos (queda prevista como alta)")
    eixo.set_ylabel("taxa de verdadeiros positivos (alta prevista como alta)")
    eixo.set_title(f"Curvas ROC no teste\n{config.AVISO_TESTE}", fontsize=10)
    eixo.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(config.FIGURAS / "13_curvas_roc.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
