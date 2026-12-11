"""Fase D, script 21: avaliação dos blocos e modelo de produção.

Etapa 1 (`--somente-r`, usa só dataset_mensal.csv, nenhum dado novo): confere a Fase B, reproduz a variante com
robusta (R) contra os números de partida e grava o modelo de produção na variante R (modelo_producao.joblib e .json).
A avaliação completa dos blocos C e B chega na etapa 2 e regrava o modelo com a variante decidida.

Reusa só as funções auxiliares do 15 (nunca o main()). Só grava nomes novos; nunca arquivos das Fases A a C.
Toda métrica de teste impressa aqui é leitura não independente: a escolha da robusta é posterior ao teste.
"""
import argparse
import hashlib
import importlib
import json
import sys
from datetime import date

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import TimeSeriesSplit

import config
import alertas

sensibilidade = importlib.import_module("15_sensibilidade_robusta")
treinar = importlib.import_module("09_treinar_modelos")

MODELOS_PRODUCAO = ["rf_classificacao", "logistica"]
TOLERANCIA_CSV = 1e-6
NOMES_PERMITIDOS = {"modelo_producao.joblib", "modelo_producao.json", "politica_alertas_teste.csv",
                    "politica_alertas_teste_final.csv"}
LEITURA_NAO_INDEPENDENTE = ("leitura não independente: o teste de 2023 em diante já foi visto e a escolha da "
                            "robusta é posterior a ele")


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def verificar_gravacao(caminho):
    """Só aceita os nomes novos da Fase D (nunca um arquivo da Fase A a C)."""
    nome = caminho.name
    if not (nome in NOMES_PERMITIDOS or caminho.stem.endswith("_faseD") or nome.startswith("24_")):
        parar(f"tentativa de gravar {nome}, que não é um nome novo da Fase D")
    return caminho


def sha256_treino(treino, variaveis):
    """SHA-256 dos dados de treino: só as colunas usadas, em serialização fixa (CSV, LF, 17 dígitos)."""
    colunas = ["mes"] + list(variaveis) + ["alvo_alta"]
    texto = treino[colunas].to_csv(index=False, float_format="%.17g", lineterminator="\n", date_format="%Y-%m-%d")
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def conferir_valor(rotulo, obtido, esperado, tolerancia):
    if abs(obtido - esperado) > tolerancia:
        parar(f"{rotulo}: obtido {obtido:.6f}, esperado {esperado:.6f} (tolerância {tolerancia:g}). "
              f"R divergiu do ponto de partida: parar e perguntar ao autor (SC-D03).")
    print(f"  {rotulo:44s} obtido {obtido:.4f}  esperado {esperado:.4f}  OK")


def montar_conjuntos():
    treino = pd.read_csv(config.DADOS_PROCESSADOS / "modelagem_treino.csv", parse_dates=["mes"])
    teste = pd.read_csv(config.DADOS_PROCESSADOS / "modelagem_teste.csv", parse_dates=["mes"])
    df = pd.read_csv(config.DADOS_PROCESSADOS / "dataset_mensal.csv", parse_dates=["mes"])
    if (len(treino), len(teste)) != tuple(config.TAMANHOS_ESPERADOS):
        parar(f"tamanhos {len(treino)} e {len(teste)}; esperado {config.TAMANHOS_ESPERADOS}")
    extras = df[["mes"] + sensibilidade.COLUNAS_ROBUSTA]
    treino_r = treino.merge(extras, on="mes", how="left", validate="one_to_one")
    teste_r = teste.merge(extras, on="mes", how="left", validate="one_to_one")
    for nome, conjunto in [("treino", treino_r), ("teste", teste_r)]:
        if conjunto[config.FEATURES_PRODUCAO_BASE].isna().any().any():
            parar(f"{nome} com valores ausentes nas variáveis da variante R: parar e perguntar ao autor")
    return treino, treino_r, teste_r


def reproduzir_r(linhas_r, met_r):
    """R contra os números de partida (1e-4) e, mais estrito, contra sensibilidade_robusta.csv."""
    esperado = config.METRICAS_ESPERADAS_ROBUSTA
    tol = esperado["tolerancia"]
    print(f"\nR contra os números de partida da Fase C (tolerância {tol:g}):")
    cv = {m: nota for _, m, _, nota, marca in linhas_r if marca == "sim"}
    for modelo, valor in esperado["cv"].items():
        conferir_valor(f"{modelo} nota de CV", cv[modelo], valor, tol)
    for modelo, metricas in esperado["teste"].items():
        for metrica, valor in metricas.items():
            conferir_valor(f"{modelo} {metrica} no teste", met_r[modelo][metrica], valor, tol)

    print(f"\nR contra sensibilidade_robusta.csv (tolerância {TOLERANCIA_CSV:g}):")
    gravado = pd.read_csv(config.TABELAS / "sensibilidade_robusta.csv")
    for _, g in gravado.iterrows():
        modelo, metrica = g["modelo"], g["metrica"]
        obtido = cv[modelo] if metrica.startswith("nota_cv") else met_r[modelo][metrica]
        if abs(obtido - g["robusta"]) > TOLERANCIA_CSV:
            parar(f"{modelo} {metrica}: obtido {obtido!r}, sensibilidade_robusta.csv tem {g['robusta']!r}")
    print(f"  {len(gravado)} valores iguais.")


def conferir_com_modelo_robusta(pipes_r, teste_r):
    """Previsões do R reproduzido idênticas às de modelos_treinados_robusta.joblib nos 33 meses do teste."""
    guardado = joblib.load(config.DADOS_PROCESSADOS / "modelos_treinados_robusta.joblib")["pipelines"]
    X = teste_r[config.FEATURES_PRODUCAO_BASE]
    for modelo in MODELOS_PRODUCAO:
        if not (np.array_equal(pipes_r[modelo].predict(X), guardado[modelo].predict(X))
                and np.array_equal(pipes_r[modelo].predict_proba(X), guardado[modelo].predict_proba(X))):
            parar(f"{modelo}: previsões do teste diferem de modelos_treinados_robusta.joblib")
    print(f"\nPrevisões nos {len(teste_r)} meses do teste idênticas às de modelos_treinados_robusta.joblib "
          f"(RF e logística, classes e probabilidades).")


def gravar_modelo_producao(pipes_r, esc_r, treino_r, nota_cv_rf, nota_cv_log):
    variaveis = list(config.FEATURES_PRODUCAO_BASE)
    hiperparametros = {m: esc_r[m] for m in MODELOS_PRODUCAO}
    joblib.dump({"pipelines": {m: pipes_r[m] for m in MODELOS_PRODUCAO}, "variaveis": variaveis,
                 "hiperparametros": hiperparametros},
                verificar_gravacao(config.MODELO_PRODUCAO_JOBLIB))
    descricao = {
        "variaveis": variaveis,
        "variante": "R",
        "hiperparametros": hiperparametros,
        "origem": ("variante R (13 variáveis da Fase B mais robusta_usd_kg_var6m e robusta_usd_kg_var12m), "
                   "mesmo protocolo da Fase B, adotada como base de produção pelo autor depois da avaliação no "
                   "teste (escolha posterior ao teste, não independente); notas de CV: "
                   f"rf_classificacao {nota_cv_rf:.4f} e logistica {nota_cv_log:.4f}; etapa 1 (--somente-r), "
                   "antes da decisão dos blocos C e B"),
        "modelo_final": config.MODELO_FINAL,
        "modelo_comparacao": config.MODELO_COMPARACAO,
        "treino_sha256": sha256_treino(treino_r, variaveis),
        "treino_linhas": int(len(treino_r)),
        "data_geracao": date.today().isoformat(),
    }
    verificar_gravacao(config.MODELO_PRODUCAO_JSON).write_text(
        json.dumps(descricao, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return descricao


def politica_nos_meses_do_teste(producao, teste_r):
    """Política de alertas aplicada ao modelo de produção gravado, mês a mês, nos 33 meses do teste.

    Só estado e A1 a A3 entram: A4 e A5 são informativos e não mudam o estado. Limiares não ajustados.
    """
    variaveis = producao["variaveis"]
    rf, logistica = producao["pipelines"]["rf_classificacao"], producao["pipelines"]["logistica"]
    linhas = []
    for i in range(len(teste_r)):
        X = teste_r.iloc[[i]][variaveis]
        p_rf, classe_rf, classe_logistica = alertas.classes_dos_modelos(rf, logistica, X)
        z = alertas.z_producao(rf, X)
        resultado = alertas.avaliar_alertas(p_rf, classe_rf, classe_logistica, z, None, None, None, None)
        estado, alvo = resultado["estado"], int(teste_r.iloc[i]["alvo_alta"])
        if estado == config.ESTADO_SEM_INDICACAO:
            desfecho = "sem indicação"
        else:
            desfecho = "acerto" if (estado == config.ESTADO_ALTA) == (alvo == 1) else "erro"
        linha = {"mes": f"{teste_r.iloc[i]['mes']:%Y-%m}", "proba_alta_rf": p_rf, "classe_rf": classe_rf,
                 "classe_logistica": classe_logistica, "estado": estado,
                 "alertas": ";".join(a["codigo"] for a in resultado["alertas"] if a["muda_estado"]),
                 "alvo_alta": alvo, "resultado": desfecho, "rotulo": "leitura não independente"}
        linha.update({f"z_{v}": z[v] for v in variaveis})
        linhas.append(linha)
    return pd.DataFrame(linhas)


def gravar_politica_teste(tabela):
    """Grava politica_alertas_teste.csv, que registra o que o autor viu antes da decisão dos blocos.

    Nunca sobrescreve: se o arquivo já existe e o conteúdo é igual, só confere; se difere, para e pergunta.
    """
    caminho = verificar_gravacao(config.TABELAS / "politica_alertas_teste.csv")
    conteudo = tabela.to_csv(index=False, lineterminator="\n").encode("utf-8")
    if caminho.exists():
        if caminho.read_bytes().replace(b"\r\n", b"\n") != conteudo:
            parar(f"{caminho.name} já existe com conteúdo diferente do resultado atual e não foi regravado. "
                  f"Terminando com erro (código 1), sem pedir resposta no terminal: o autor decide antes de qualquer troca.")
        print(f"{caminho.name} já existe e é idêntico ao resultado atual; não foi regravado.")
        return
    caminho.write_bytes(conteudo)
    print(f"Gravado: {caminho.name}")


def imprimir_politica(tabela):
    print(f"\nPOLÍTICA DE ALERTAS nos {len(tabela)} meses do teste, com o modelo de produção gravado "
          f"(limiares {config.LIMIAR_QUEDA:.2f} e {config.LIMIAR_ALTA:.2f} fixados antes, não ajustados; "
          f"A4 e A5 são informativos e ficam fora; {LEITURA_NAO_INDEPENDENTE}).")
    for estado in (config.ESTADO_QUEDA, config.ESTADO_ALTA, config.ESTADO_SEM_INDICACAO):
        parte = tabela[tabela["estado"] == estado]
        meses = ", ".join(parte["mes"]) if len(parte) else "nenhum"
        print(f"  {estado}: {len(parte)} meses ({meses})")
    indicados = tabela[tabela["estado"] != config.ESTADO_SEM_INDICACAO]
    acertos = int((indicados["resultado"] == "acerto").sum())
    print(f"  Meses com indicação: {len(indicados)}; acertos {acertos} e erros {len(indicados) - acertos}.")
    for codigo in ("A1", "A2", "A3"):
        marcados = tabela[tabela["alertas"].str.contains(codigo, na=False)]
        print(f"  {codigo} em {len(marcados)} meses" + (f" ({', '.join(marcados['mes'])})" if len(marcados) else ""))
    print(f"  Alta no alvo em {int(tabela['alvo_alta'].sum())} dos {len(tabela)} meses.")


def somente_r():
    antes = sensibilidade.hashes()
    print("SHA-256 dos arquivos da Fase B ANTES:")
    for nome, h in antes.items():
        print(f"  {nome:34s} {h}")

    treino, treino_r, teste_r = montar_conjuntos()
    print(f"\nTreino {len(treino_r)} linhas e teste {len(teste_r)} linhas, as mesmas da Fase B; "
          f"variante R com {len(config.FEATURES_PRODUCAO_BASE)} variáveis.")

    divisoes = list(TimeSeriesSplit(n_splits=config.N_SPLITS_CV, test_size=config.TAMANHO_VALIDACAO_CV,
                                    gap=config.GAP_MESES).split(treino))
    treinar.mostrar_divisoes(treino, divisoes)

    linhas_base, esc_base, _ = sensibilidade.rodar_protocolo(treino, divisoes, config.FEATURES_MODELO)
    sensibilidade.conferir_com_fase_b(linhas_base, esc_base)

    linhas_r, esc_r, pipes_r = sensibilidade.rodar_protocolo(treino_r, divisoes, config.FEATURES_PRODUCAO_BASE)
    met_r, _, _ = sensibilidade.metricas_teste(pipes_r, teste_r, config.FEATURES_PRODUCAO_BASE)
    reproduzir_r(linhas_r, met_r)
    conferir_com_modelo_robusta(pipes_r, teste_r)

    cv = {m: nota for _, m, _, nota, marca in linhas_r if marca == "sim"}
    descricao = gravar_modelo_producao(pipes_r, esc_r, treino_r, cv["rf_classificacao"], cv["logistica"])
    print(f"\nGravados: {config.MODELO_PRODUCAO_JOBLIB.name} e {config.MODELO_PRODUCAO_JSON.name} "
          f"(variante {descricao['variante']}, {len(descricao['variaveis'])} variáveis)")
    print(f"Hiperparâmetros: {descricao['hiperparametros']}")
    print(f"AVISO: {config.AVISO_TESTE}")
    rf = met_r["rf_classificacao"]
    print(f"RF no teste (macro-F1 {rf['macro_f1']:.4f}, AUC-ROC {rf['auc_roc']:.4f}): {LEITURA_NAO_INDEPENDENTE}.")

    producao = joblib.load(config.MODELO_PRODUCAO_JOBLIB)
    tabela = politica_nos_meses_do_teste(producao, teste_r)
    imprimir_politica(tabela)
    gravar_politica_teste(tabela)

    depois = sensibilidade.hashes()
    print("\nSHA-256 dos arquivos da Fase B DEPOIS:")
    for nome, h in depois.items():
        print(f"  {nome:34s} {h}  {'IGUAL' if h == antes[nome] else 'DIFERENTE'}")
    if depois != antes:
        parar("algum arquivo da Fase B mudou")
    print("Confirmado: os três arquivos da Fase B são idênticos antes e depois.")
    print(f"config.FEATURES_MODELO restaurada: {len(config.FEATURES_MODELO)} variáveis")


def main():
    analise = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analise.add_argument("--somente-r", action="store_true",
                         help="etapa 1: só a variante R (reprodução e modelo de produção), sem dado novo")
    argumentos = analise.parse_args()
    if not argumentos.somente_r:
        parar("a avaliação completa dos blocos C e B ainda não está implementada (US5); use --somente-r")
    somente_r()


if __name__ == "__main__":
    main()
