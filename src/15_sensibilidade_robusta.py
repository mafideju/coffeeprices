"""Análise de sensibilidade: o preço do robusta (proxy do conilon) acrescenta algo ao arábica?

Variante pré-registrada: as 13 variáveis mais robusta_usd_kg_var6m e robusta_usd_kg_var12m, com o mesmo
protocolo da Fase B (mesma validação cruzada, grades, pesos, semente e tolerâncias). Usa só as funções
auxiliares do 09 (nunca o main()) e grava apenas arquivos com sufixo _robusta. A variante NÃO substitui o
modelo final nem as 13 variáveis do modelo principal.
"""
import hashlib
import importlib
import sys

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score,
                             mean_absolute_error, mean_squared_error, roc_auc_score)
from sklearn.model_selection import TimeSeriesSplit

import config

treinar = importlib.import_module("09_treinar_modelos")
erros = importlib.import_module("14_analise_erros")

MODELOS = ["logistica", "rf_classificacao", "ridge", "rf_regressao"]
CLASSIFICACAO = ["logistica", "rf_classificacao"]
COLUNAS_ROBUSTA = ["robusta_usd_kg_var6m", "robusta_usd_kg_var12m"]
ARQUIVOS_FASE_B = [config.TABELAS / "validacao_cruzada.csv", config.TABELAS / "hiperparametros_escolhidos.csv",
                   config.DADOS_PROCESSADOS / "modelos_treinados.joblib"]
TOLERANCIA_NOTA = 1e-12


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def hashes():
    return {a.name: hashlib.sha256(a.read_bytes()).hexdigest() for a in ARQUIVOS_FASE_B}


def verificar_gravacao(caminho):
    """Só arquivos com sufixo _robusta podem ser gravados por este script."""
    if not caminho.stem.endswith("_robusta"):
        parar(f"tentativa de gravar {caminho.name}, que não tem o sufixo _robusta")
    return caminho


def grades():
    """As mesmas grades do main() do 09, montadas a partir do config."""
    g = {"logistica": [{"C": c} for c in config.GRADE_LOGISTICA_C],
         "ridge": [{"alpha": a} for a in config.GRADE_RIDGE_ALPHA]}
    grade_rf = [{"max_depth": d, "min_samples_leaf": m}
                for d in config.GRADE_RF_MAX_DEPTH for m in config.GRADE_RF_MIN_SAMPLES_LEAF]
    g["rf_classificacao"] = grade_rf
    g["rf_regressao"] = grade_rf
    return g


def rodar_protocolo(treino, divisoes, features):
    """Roda o protocolo do 09 (grade, escolha pela tolerância, ajuste final) com a lista de variáveis dada.

    config.FEATURES_MODELO é trocada só durante a chamada e restaurada no finally, mesmo se der erro.
    """
    original = config.FEATURES_MODELO
    config.FEATURES_MODELO = features
    try:
        linhas, escolhidas, finais = [], {}, {}
        for modelo, grade in grades().items():
            novas, escolhida, final = treinar.ajustar_modelo(treino, divisoes, modelo, grade)
            linhas += novas
            escolhidas[modelo], finais[modelo] = escolhida, final
        return linhas, escolhidas, finais
    finally:
        config.FEATURES_MODELO = original


def conferir_com_fase_b(linhas, escolhidas):
    """Verificação prévia: o caminho com as 13 variáveis tem de reproduzir validacao_cruzada.csv e as escolhas."""
    gravado = pd.read_csv(config.TABELAS / "validacao_cruzada.csv")
    gravado = gravado[gravado["escolhida"] != "baseline"].reset_index(drop=True)
    if len(gravado) != len(linhas):
        parar(f"a verificação prévia gerou {len(linhas)} linhas e validacao_cruzada.csv tem {len(gravado)}")
    for (tarefa, modelo, hiper, nota, marca), (_, g) in zip(linhas, gravado.iterrows()):
        if modelo != g["modelo"] or hiper != g["hiperparametros"] or (marca == "sim") != (g["escolhida"] == "sim"):
            parar(f"verificação prévia: {modelo} {hiper} difere do arquivo ({g['modelo']} {g['hiperparametros']})")
        if abs(nota - g["nota"]) > TOLERANCIA_NOTA:
            parar(f"verificação prévia: {modelo} {hiper} nota {nota!r} difere de {g['nota']!r}")
    print(f"Verificação prévia OK: com as 13 variáveis, as {len(linhas)} notas e as escolhas reproduzem "
          f"validacao_cruzada.csv (diferença máxima permitida {TOLERANCIA_NOTA:g}).")


def metricas_teste(pipes, teste, features):
    """Métricas no teste de cada modelo, com as variáveis do respectivo conjunto."""
    X, y, y_acum = teste[features], teste["alvo_alta"].astype(int), teste["alvo_acum_12m"]
    saida, previsto, proba = {}, {}, {}
    for modelo in CLASSIFICACAO:
        p = pipes[modelo].predict(X)
        proba[modelo] = pipes[modelo].predict_proba(X)[:, 1]
        previsto[modelo] = p
        saida[modelo] = {"macro_f1": f1_score(y, p, average="macro", labels=[0, 1], zero_division=0),
                         "acuracia_balanceada": balanced_accuracy_score(y, p),
                         "acuracia": accuracy_score(y, p),
                         "f1_alta": f1_score(y, p, labels=[1], average=None, zero_division=0)[0],
                         "auc_roc": roc_auc_score(y, proba[modelo])}
    for modelo in ["ridge", "rf_regressao"]:
        p = pipes[modelo].predict(X)
        saida[modelo] = {"rmse": float(np.sqrt(mean_squared_error(y_acum, p))),
                         "mae": mean_absolute_error(y_acum, p)}
    return saida, previsto, proba


def tabela_lado_a_lado(linhas_base, linhas_rob, esc_base, esc_rob, met_base, met_rob):
    cv_base = {l[1]: l[3] for l in linhas_base if l[4] == "sim"}
    cv_rob = {l[1]: l[3] for l in linhas_rob if l[4] == "sim"}
    saida = []
    for modelo in MODELOS:
        classificacao = modelo in CLASSIFICACAO
        itens = [("nota_cv_macro_f1" if classificacao else "nota_cv_rmse", cv_base[modelo], cv_rob[modelo])]
        itens += [(m, met_base[modelo][m], met_rob[modelo][m]) for m in met_base[modelo]]
        for metrica, b, r in itens:
            saida.append({"tarefa": "classificacao" if classificacao else "regressao", "modelo": modelo,
                          "metrica": metrica, "melhor": "maior" if (classificacao and "rmse" not in metrica) else "menor",
                          "base": b, "robusta": r, "diferenca_robusta_menos_base": r - b,
                          "hiperparametros_base": str(esc_base[modelo]),
                          "hiperparametros_robusta": str(esc_rob[modelo])})
    return pd.DataFrame(saida)


def correlacoes(df):
    treino = df[df["mes"].dt.year <= config.ANO_FIM_TREINO - 1]
    linhas = []
    for nome, a, r in [("niveis", "arabica_usd_kg", "robusta_usd_kg"),
                       ("var6m", "arabica_usd_kg_var6m", "robusta_usd_kg_var6m"),
                       ("var12m", "arabica_usd_kg_var12m", "robusta_usd_kg_var12m")]:
        for periodo, parte in [("treino (2016-01 a 2021-12)", treino), ("todo o periodo (2016-01 a 2026-09)", df)]:
            p = parte[[a, r]].dropna()
            linhas.append({"serie": nome, "periodo": periodo, "correlacao_pearson": p[a].corr(p[r]),
                           "n_meses": len(p)})
    return pd.DataFrame(linhas)


def figura(df):
    """Arábica e robusta em base 100 (2016-01 = 100)."""
    fig, eixo = plt.subplots(figsize=(12, 5.5))
    for coluna, rotulo, cor in [("arabica_usd_kg", "arábica", "#8c564b"), ("robusta_usd_kg", "robusta", "#1f77b4")]:
        eixo.plot(df["mes"], df[coluna] / df[coluna].iloc[0] * 100, label=rotulo, color=cor, linewidth=2)
    eixo.axvspan(pd.Timestamp("2023-01-01"), df["mes"].max(), color="gray", alpha=0.12, label="período do teste (2023-01 em diante)")
    eixo.axhline(100, color="black", linewidth=0.5)
    eixo.set_ylabel("preço em dólares por kg (base 100 = 2016-01)")
    eixo.set_title("Preço internacional do café: arábica contra robusta (base 100 em 2016-01)", fontsize=10)
    eixo.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(verificar_gravacao(config.FIGURAS / "16_arabica_vs_robusta.png"), dpi=150)
    plt.close(fig)


def imprimir_diagnosticos(df, teste, prev_base, prev_rob, proba_base, proba_rob, pipes_base, pipes_rob):
    """Impressões pedidas pelo autor; nada disto vira arquivo."""
    print("\n(1) Variação em 12 meses (%) de arábica e robusta, 2023-05 a 2023-12:")
    janela = df[(df["mes"] >= "2023-05-01") & (df["mes"] <= "2023-12-01")]
    print(janela[["mes", "arabica_usd_kg_var12m", "robusta_usd_kg_var12m"]].assign(
        mes=lambda d: d["mes"].dt.strftime("%Y-%m")).round(2).to_string(index=False))

    print("\n(2) Erros por ano e tipo, RF base contra RF com robusta (e logística, para comparação):")
    for modelo in CLASSIFICACAO:
        reg = {}
        for versao, prev, proba in [("base", prev_base, proba_base), ("robusta", prev_rob, proba_rob)]:
            quadro = teste[["mes", "alvo_alta", "alvo_acum_12m"]].copy()
            quadro[f"previsto_{modelo}"], quadro[f"proba_alta_{modelo}"] = prev[modelo], proba[modelo]
            reg[versao] = erros.montar_registro(quadro, modelo)
        contagem = []
        for ano in [2023, 2024, 2025, "todos"]:
            linha = {"ano": ano}
            for versao in ("base", "robusta"):
                parte = reg[versao] if ano == "todos" else reg[versao][reg[versao]["ano"] == ano]
                for tipo in erros.TIPOS:
                    linha[f"{tipo}_{versao}"] = int((parte["tipo"] == tipo).sum())
            contagem.append(linha)
        print(f"  {modelo}:")
        print(pd.DataFrame(contagem).to_string(index=False))
        if modelo == "rf_classificacao":
            lado = reg["base"][["mes", "alvo_acum_12m", "tipo", "proba_alta"]].merge(
                reg["robusta"][["mes", "tipo", "proba_alta"]], on="mes", suffixes=("_base", "_robusta"))
            muda = lado[lado["tipo_base"] != lado["tipo_robusta"]]
            print(f"  Meses do RF em que o tipo mudou entre base e robusta: {len(muda)}")
            if len(muda):
                print(muda.assign(mes=muda["mes"].dt.strftime("%Y-%m")).round(4).to_string(index=False))
            fn23 = lado[(lado["mes"] >= "2023-05-01") & (lado["mes"] <= "2023-12-01")]
            print("  RF, 2023-05 a 2023-12 (os FN da base):")
            print(fn23.assign(mes=fn23["mes"].dt.strftime("%Y-%m")).round(4).to_string(index=False))

    print("\n(3) Importância das variáveis")
    print("  RF de classificação, base (13 variáveis) e variante (15), importância normalizada:")
    imp_b = pd.Series(pipes_base["rf_classificacao"].named_steps["modelo"].feature_importances_,
                      index=config.FEATURES_MODELO, name="rf_base")
    imp_r = pd.Series(pipes_rob["rf_classificacao"].named_steps["modelo"].feature_importances_,
                      index=config.FEATURES_MODELO_ROBUSTA, name="rf_robusta")
    tab = pd.concat([imp_b, imp_r], axis=1).sort_values("rf_robusta", ascending=False)
    print(tab.round(4).fillna("").to_string())
    grupo = lambda s: (s[s.index.str.startswith("arabica")].sum(), s[s.index.str.startswith("robusta")].sum())
    print(f"  Soma da importância: arábica {grupo(imp_r)[0]:.4f} e robusta {grupo(imp_r)[1]:.4f} na variante "
          f"(arábica {grupo(imp_b)[0]:.4f} na base)")
    coef = pd.Series(pipes_rob["logistica"].named_steps["modelo"].coef_.ravel(),
                     index=config.FEATURES_MODELO_ROBUSTA, name="coef_logistica_robusta")
    coef_b = pd.Series(pipes_base["logistica"].named_steps["modelo"].coef_.ravel(),
                       index=config.FEATURES_MODELO, name="coef_logistica_base")
    print("  Logística (coeficientes padronizados; positivo empurra para 'alta'), variante e base:")
    tab = pd.concat([coef, coef_b], axis=1).reindex(coef.abs().sort_values(ascending=False).index)
    print(tab.round(4).fillna("").to_string())


def main():
    antes = hashes()
    print("SHA-256 dos arquivos da Fase B ANTES:")
    for nome, h in antes.items():
        print(f"  {nome:34s} {h}")

    treino = pd.read_csv(config.DADOS_PROCESSADOS / "modelagem_treino.csv", parse_dates=["mes"])
    teste = pd.read_csv(config.DADOS_PROCESSADOS / "modelagem_teste.csv", parse_dates=["mes"])
    df = pd.read_csv(config.DADOS_PROCESSADOS / "dataset_mensal.csv", parse_dates=["mes"])
    if (len(treino), len(teste)) != tuple(config.TAMANHOS_ESPERADOS):
        parar(f"tamanhos {len(treino)} e {len(teste)}; esperado {config.TAMANHOS_ESPERADOS}")
    extras = df[["mes"] + COLUNAS_ROBUSTA]
    treino_r = treino.merge(extras, on="mes", how="left", validate="one_to_one")
    teste_r = teste.merge(extras, on="mes", how="left", validate="one_to_one")
    for nome, conjunto in [("treino", treino_r), ("teste", teste_r)]:
        if conjunto[config.FEATURES_MODELO_ROBUSTA].isna().any().any():
            parar(f"{nome} com valores ausentes nas variáveis da variante")
    print(f"\nTreino {len(treino_r)} linhas e teste {len(teste_r)} linhas, as mesmas da Fase B, "
          f"com {len(config.FEATURES_MODELO_ROBUSTA)} variáveis na variante.")

    divisoes = list(TimeSeriesSplit(n_splits=config.N_SPLITS_CV, test_size=config.TAMANHO_VALIDACAO_CV,
                                    gap=config.GAP_MESES).split(treino))
    treinar.mostrar_divisoes(treino, divisoes)

    # Verificação prévia: o mesmo caminho, com as 13 variáveis, reproduz a Fase B
    linhas_base, esc_base, _ = rodar_protocolo(treino, divisoes, config.FEATURES_MODELO)
    conferir_com_fase_b(linhas_base, esc_base)

    # Variante com robusta (mesmo protocolo)
    linhas_rob, esc_rob, pipes_rob = rodar_protocolo(treino_r, divisoes, config.FEATURES_MODELO_ROBUSTA)
    for modelo in MODELOS:
        print(f"\n{modelo} com robusta (nota agrupada da validação cruzada):")
        for tarefa, m, hiper, nota, marca in linhas_rob:
            if m == modelo:
                print(f"  {hiper:45s} {nota:.4f} {'<- escolhida' if marca else ''}")

    # Modelos congelados da Fase B (só leitura) para a comparação no teste
    pipes_base = joblib.load(config.DADOS_PROCESSADOS / "modelos_treinados.joblib")["pipelines"]
    met_base, prev_base, proba_base = metricas_teste(pipes_base, teste, config.FEATURES_MODELO)
    met_rob, prev_rob, proba_rob = metricas_teste(pipes_rob, teste_r, config.FEATURES_MODELO_ROBUSTA)

    comparacao = tabela_lado_a_lado(linhas_base, linhas_rob, esc_base, esc_rob, met_base, met_rob)
    corr = correlacoes(df)
    comparacao.to_csv(verificar_gravacao(config.TABELAS / "sensibilidade_robusta.csv"), index=False)
    corr.to_csv(verificar_gravacao(config.TABELAS / "correlacao_arabica_robusta.csv"), index=False)
    joblib.dump({"pipelines": pipes_rob, "variaveis": config.FEATURES_MODELO_ROBUSTA,
                 "hiperparametros": esc_rob},
                verificar_gravacao(config.DADOS_PROCESSADOS / "modelos_treinados_robusta.joblib"))
    figura(df)

    print(f"\nAVISO: {config.AVISO_TESTE}")
    print("\nCorrelação de Pearson, arábica x robusta:")
    print(corr.round(4).to_string(index=False))
    print("\nBase (13 variáveis) x com robusta (15 variáveis): nota agrupada na CV e métricas no teste")
    mostrar = comparacao.drop(columns=["melhor", "hiperparametros_base", "hiperparametros_robusta"]).round(4)
    print(mostrar.to_string(index=False))
    print("\nHiperparâmetros escolhidos (base | robusta):")
    for modelo in MODELOS:
        print(f"  {modelo:18s} {esc_base[modelo]} | {esc_rob[modelo]}")

    imprimir_diagnosticos(df, teste, prev_base, prev_rob, proba_base, proba_rob, pipes_base, pipes_rob)

    depois = hashes()
    print("\nSHA-256 dos arquivos da Fase B DEPOIS:")
    for nome, h in depois.items():
        print(f"  {nome:34s} {h}  {'IGUAL' if h == antes[nome] else 'DIFERENTE'}")
    if depois != antes:
        parar("algum arquivo da Fase B mudou")
    print("Confirmado: os três arquivos da Fase B são idênticos antes e depois. A variante não substitui o "
          "modelo final nem as 13 variáveis do modelo principal.")
    print(f"\nGravados: sensibilidade_robusta.csv, correlacao_arabica_robusta.csv, "
          f"modelos_treinados_robusta.joblib e 16_arabica_vs_robusta.png")
    print(f"config.FEATURES_MODELO restaurada: {len(config.FEATURES_MODELO)} variáveis")


if __name__ == "__main__":
    main()
