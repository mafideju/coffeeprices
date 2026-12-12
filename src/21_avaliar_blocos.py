"""Fase D, script 21: avaliação dos blocos e modelo de produção.

Etapa 2 (sem opção): avalia R, R+C, R+B e R+C+B, decide pelos blocos (regra 3.3) e regrava o modelo de produção.

Etapa 1 (`--somente-r`, usa só dataset_mensal.csv, nenhum dado novo): confere a Fase B, reproduz a variante com
robusta (R) contra os números de partida e grava o modelo de produção na variante R (modelo_producao.joblib e .json).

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
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import TimeSeriesSplit

import alertas
import blocos
import config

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


PRECISA_SINAL = {"conab_var_prod_total": "H1", "conab_bienal_arabica": "H5", "chuva_anom_ba_l3": "H8", "chuva_anom_ba_l6": "H8"}
ARQ_DATASET_FASE_D = config.ARQ_DATASET_FASE_D


def montar_variantes(treino_r, teste_r):
    """Junta as colunas dos blocos C e B (dataset_mensal_faseD.csv) a treino e teste por `mes`, mantendo 72 e 33 linhas."""
    dataset = pd.read_csv(ARQ_DATASET_FASE_D, parse_dates=["mes"], float_precision="round_trip")
    colunas = ["mes"] + config.FEATURES_BLOCO_C + config.FEATURES_BLOCO_B
    treino_d = treino_r.merge(dataset[colunas], on="mes", how="left", validate="one_to_one")
    teste_d = teste_r.merge(dataset[colunas], on="mes", how="left", validate="one_to_one")
    if (len(treino_d), len(teste_d)) != tuple(config.TAMANHOS_ESPERADOS):
        parar(f"depois da junção: treino {len(treino_d)} e teste {len(teste_d)}; esperado {config.TAMANHOS_ESPERADOS}")
    for nome, conjunto in [("treino", treino_d), ("teste", teste_d)]:
        ausentes = conjunto[colunas[1:]].isna().sum()
        if ausentes.any():
            parar(f"{nome} com valor ausente nas variáveis dos blocos ({ausentes[ausentes > 0].to_dict()}): "
                  f"parar e perguntar ao autor")
    return treino_d, teste_d


def previsoes_de_validacao(treino, divisoes, modelo, params, features):
    """Previsões fora da amostra das divisões da CV (as mesmas de `nota_configuracao`), para RMSE e MAE da regressão."""
    classificacao = modelo in sensibilidade.CLASSIFICACAO
    alvo = "alvo_alta" if classificacao else "alvo_acum_12m"
    original = config.FEATURES_MODELO
    config.FEATURES_MODELO = features
    try:
        reais, previsoes = [], []
        for idx_treino, idx_val in divisoes:
            t, v = treino.iloc[idx_treino], treino.iloc[idx_val]
            pipe = treinar.criar_pipeline(modelo, params)
            pipe.fit(t[features], t[alvo])
            reais += list(v[alvo])
            previsoes += list(pipe.predict(v[features]))
        return np.array(reais, dtype=float), np.array(previsoes, dtype=float)
    finally:
        config.FEATURES_MODELO = original


def metricas_da_variante(variante, linhas, escolhas, pipes, treino_v, teste_v, divisoes, features):
    """Linhas longas (variante, modelo, conjunto, metrica, valor) de CV e de teste; tudo leitura não independente."""
    saida = []

    def somar(modelo, conjunto, metrica, valor):
        saida.append({"variante": variante, "modelo": modelo, "conjunto": conjunto, "metrica": metrica,
                      "valor": round(float(valor), 6), "rotulo": LEITURA_NAO_INDEPENDENTE})

    nota_cv = {m: nota for _, m, _, nota, marca in linhas if marca == "sim"}
    met, previsto, proba = sensibilidade.metricas_teste(pipes, teste_v, features)
    y = teste_v["alvo_alta"].astype(int)
    for modelo in sensibilidade.CLASSIFICACAO:
        somar(modelo, "cv", "macro_f1", nota_cv[modelo])
        for metrica, valor in met[modelo].items():
            somar(modelo, "teste", metrica, valor)
        p, r, f, _ = precision_recall_fscore_support(y, previsto[modelo], labels=[0, 1], zero_division=0)
        for classe in (0, 1):
            somar(modelo, "teste", f"precisao_classe{classe}", p[classe])
            somar(modelo, "teste", f"recall_classe{classe}", r[classe])
            somar(modelo, "teste", f"f1_classe{classe}", f[classe])
        matriz = confusion_matrix(y, previsto[modelo], labels=[0, 1])
        for i in (0, 1):
            for j in (0, 1):
                somar(modelo, "teste", f"matriz_real{i}_previsto{j}", matriz[i, j])
    for modelo in ("ridge", "rf_regressao"):
        reais, previsoes = previsoes_de_validacao(treino_v, divisoes, modelo, escolhas[modelo], features)
        somar(modelo, "cv", "rmse", np.sqrt(np.mean((reais - previsoes) ** 2)))
        somar(modelo, "cv", "mae", np.mean(np.abs(reais - previsoes)))
        somar(modelo, "teste", "rmse", met[modelo]["rmse"])
        somar(modelo, "teste", "mae", met[modelo]["mae"])
    return saida, met, previsto, proba


def coeficientes_e_importancias(variante, pipes, features):
    logistica = pipes["logistica"].named_steps["modelo"].coef_[0]
    importancia = pipes["rf_classificacao"].named_steps["modelo"].feature_importances_
    linhas = []
    for i, variavel in enumerate(features):
        esperado = "negativo" if variavel in PRECISA_SINAL else ""
        obtido = "positivo" if logistica[i] > 0 else "negativo" if logistica[i] < 0 else "zero"
        linhas.append({"variante": variante, "variavel": variavel, "hipotese": PRECISA_SINAL.get(variavel, ""),
                       "coef_logistica_padronizado": round(float(logistica[i]), 6),
                       "importancia_rf": round(float(importancia[i]), 6), "sinal_esperado": esperado,
                       "sinal_obtido": obtido, "confere": ("sim" if esperado == obtido else "não") if esperado else "",
                       "rotulo": LEITURA_NAO_INDEPENDENTE})
    return linhas


def erros_por_ano(rotulo, teste, previsto):
    y = teste["alvo_alta"].astype(int).to_numpy()
    p = np.asarray(previsto)
    linhas = []
    for ano in sorted(teste["mes"].dt.year.unique()):
        m = (teste["mes"].dt.year == ano).to_numpy()
        linhas.append({"modelo": rotulo, "ano": int(ano), "meses": int(m.sum()),
                       "acertos": int((y[m] == p[m]).sum()),
                       "falsos_positivos": int(((p[m] == 1) & (y[m] == 0)).sum()),
                       "falsos_negativos": int(((p[m] == 0) & (y[m] == 1)).sum()),
                       "rotulo": LEITURA_NAO_INDEPENDENTE})
    return linhas


def figura_comparacao(notas_rf, notas_log):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figura, eixo = plt.subplots(figsize=(8, 4.5))
    x = np.arange(len(blocos.VARIANTES))
    eixo.bar(x - 0.2, [notas_rf[v] for v in blocos.VARIANTES], width=0.4, label="RF (decide)")
    eixo.bar(x + 0.2, [notas_log[v] for v in blocos.VARIANTES], width=0.4, label="logística (só relato)", alpha=0.6)
    eixo.set_xticks(x)
    eixo.set_xticklabels(blocos.VARIANTES)
    eixo.set_ylabel("macro-F1 agrupado da CV")
    eixo.set_title("Comparação das 4 variantes na validação cruzada\n(quase sem ganho: leitura não independente)")
    eixo.legend()
    figura.tight_layout()
    figura.savefig(verificar_gravacao(config.FIGURAS / "24_comparacao_blocos_cv.png"), dpi=150)
    plt.close(figura)


def gravar_modelo_final(decisao, pipes, escolhas, treino_v, features, notas_rf, notas_log):
    """Regrava modelo_producao.joblib e .json com a variante decidida e o resumo versionado para o painel."""
    hiperparametros = {m: escolhas[m] for m in MODELOS_PRODUCAO}
    joblib.dump({"pipelines": {m: pipes[m] for m in MODELOS_PRODUCAO}, "variaveis": list(features),
                 "hiperparametros": hiperparametros}, verificar_gravacao(config.MODELO_PRODUCAO_JOBLIB))
    origem = ("decisão dos blocos pela regra 3.3 do pré-registro, notas de CV do RF (macro-F1 agrupado): "
              + "; ".join(f"{v} {notas_rf[v]:.4f}" for v in blocos.VARIANTES)
              + f"; variante decidida: {decisao['variante']}. A base R (13 variáveis da Fase B mais robusta_usd_kg_var6m e "
                "robusta_usd_kg_var12m) foi escolhida depois da avaliação no teste (escolha posterior ao teste, não independente)")
    descricao = {"variaveis": list(features), "variante": decisao["variante"], "hiperparametros": hiperparametros,
                 "origem": origem, "modelo_final": config.MODELO_FINAL, "modelo_comparacao": config.MODELO_COMPARACAO,
                 "treino_sha256": sha256_treino(treino_v, features), "treino_linhas": int(len(treino_v)),
                 "data_geracao": date.today().isoformat()}
    verificar_gravacao(config.MODELO_PRODUCAO_JSON).write_text(
        json.dumps(descricao, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    resumo = [{"item": "variavel", "modelo": "producao", "nome": v, "valor": i + 1} for i, v in enumerate(features)]
    for modelo in MODELOS_PRODUCAO:
        for nome, valor in hiperparametros[modelo].items():
            resumo.append({"item": "hiperparametro", "modelo": modelo, "nome": nome, "valor": valor})
    for nome in ("variante", "origem", "modelo_final", "modelo_comparacao", "treino_sha256", "treino_linhas"):
        resumo.append({"item": "metadado", "modelo": "producao", "nome": nome, "valor": descricao[nome]})
    verificar_gravacao(config.TABELAS / "modelo_producao_resumo_faseD.csv")
    pd.DataFrame(resumo).to_csv(config.TABELAS / "modelo_producao_resumo_faseD.csv", index=False, lineterminator="\n")
    return descricao


def sha256_arquivo(caminho):
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def politica_final(decisao, producao, teste_v):
    """Regera a política com o modelo final sem sobrescrever o arquivo da US2 (o que o autor viu antes da decisão)."""
    caminho_us2 = config.TABELAS / "politica_alertas_teste.csv"
    tabela = politica_nos_meses_do_teste(producao, teste_v)
    conteudo = tabela.to_csv(index=False, lineterminator="\n").encode("utf-8")
    if decisao["variante"] == "R":
        if caminho_us2.read_bytes().replace(b"\r\n", b"\n") != conteudo:
            parar("a produção ficou em R, mas a política regerada difere de politica_alertas_teste.csv")
        print("\nProdução em R: a política regerada é idêntica ao politica_alertas_teste.csv da US2 (nada gravado).")
        return
    antigo = pd.read_csv(caminho_us2)
    verificar_gravacao(config.TABELAS / "politica_alertas_teste_final.csv").write_bytes(conteudo)
    print(f"\nGravado politica_alertas_teste_final.csv ({len(tabela)} meses); o da US2 não foi tocado.")
    mudou = tabela[tabela["estado"].to_numpy() != antigo["estado"].to_numpy()]
    print(f"  Meses cujo estado mudou em relação ao arquivo da US2: {len(mudou)}")
    for i in mudou.index:
        print(f"    {tabela.loc[i, 'mes']}: {antigo.loc[i, 'estado']} -> {tabela.loc[i, 'estado']}")
    imprimir_politica(tabela)


def completo():
    antes = sensibilidade.hashes()
    politica_us2 = config.TABELAS / "politica_alertas_teste.csv"
    sha_politica_antes = sha256_arquivo(politica_us2)
    print("SHA-256 dos arquivos da Fase B ANTES:")
    for nome, h in antes.items():
        print(f"  {nome:34s} {h}")
    print(f"  politica_alertas_teste.csv        {sha_politica_antes}")

    treino, treino_r, teste_r = montar_conjuntos()
    treino_d, teste_d = montar_variantes(treino_r, teste_r)
    print(f"\nTreino {len(treino_d)} e teste {len(teste_d)} linhas, as mesmas da Fase B; variantes: "
          + ", ".join(f"{v} {len(config.VARIANTES_BLOCOS[v])} variáveis" for v in blocos.VARIANTES))

    divisoes = list(TimeSeriesSplit(n_splits=config.N_SPLITS_CV, test_size=config.TAMANHO_VALIDACAO_CV,
                                    gap=config.GAP_MESES).split(treino))
    treinar.mostrar_divisoes(treino, divisoes)
    linhas_base, esc_base, pipes_base = sensibilidade.rodar_protocolo(treino, divisoes, config.FEATURES_MODELO)
    sensibilidade.conferir_com_fase_b(linhas_base, esc_base)
    met_base, previsto_base, _ = sensibilidade.metricas_teste(pipes_base, teste_d, config.FEATURES_MODELO)

    resultados, comparacao, coeficientes = {}, [], []
    for variante in blocos.VARIANTES:
        features = list(config.VARIANTES_BLOCOS[variante])
        linhas, escolhas, pipes = sensibilidade.rodar_protocolo(treino_d, divisoes, features)
        print(f"\nVariante {variante} ({len(features)} variáveis): notas de CV")
        for tarefa, modelo, hiper, nota, marca in linhas:
            print(f"  {modelo:18s} {hiper:42s} {nota:.4f} {'<- escolhida' if marca == 'sim' else ''}")
        saida, met, previsto, proba = metricas_da_variante(variante, linhas, escolhas, pipes, treino_d, teste_d,
                                                           divisoes, features)
        comparacao += saida
        coeficientes += coeficientes_e_importancias(variante, pipes, features)
        resultados[variante] = {"linhas": linhas, "escolhas": escolhas, "pipes": pipes, "met": met,
                                "previsto": previsto, "features": features}
        print(f"config.FEATURES_MODELO restaurada: {len(config.FEATURES_MODELO)} variáveis")

    r = resultados["R"]
    reproduzir_r(r["linhas"], r["met"])
    conferir_com_modelo_robusta(r["pipes"], teste_d)

    notas_rf = {v: next(n for _, m, _, n, marca in resultados[v]["linhas"] if marca == "sim" and m == "rf_classificacao")
                for v in blocos.VARIANTES}
    notas_log = {v: next(n for _, m, _, n, marca in resultados[v]["linhas"] if marca == "sim" and m == "logistica")
                 for v in blocos.VARIANTES}
    decisao = blocos.decidir(notas_rf)
    texto = blocos.texto_da_decisao(notas_rf, decisao)
    verificar_gravacao(config.TABELAS / "decisao_blocos_faseD.txt").write_text(texto, encoding="utf-8", newline="\n")
    print("\n" + texto)

    pd.DataFrame(comparacao).to_csv(verificar_gravacao(config.TABELAS / "comparacao_blocos_faseD.csv"), index=False,
                                    lineterminator="\n")
    pd.DataFrame(coeficientes).to_csv(verificar_gravacao(config.TABELAS / "coeficientes_importancias_faseD.csv"),
                                      index=False, lineterminator="\n")
    escolhida = resultados[decisao["variante"]]
    erros = erros_por_ano("13_variaveis_faseB", teste_d, previsto_base["rf_classificacao"]) \
        + erros_por_ano(f"producao_{decisao['variante']}", teste_d, escolhida["previsto"]["rf_classificacao"])
    pd.DataFrame(erros).to_csv(verificar_gravacao(config.TABELAS / "erros_producao_faseD.csv"), index=False,
                               lineterminator="\n")
    figura_comparacao(notas_rf, notas_log)
    print("Gravados: comparacao_blocos_faseD.csv, coeficientes_importancias_faseD.csv, erros_producao_faseD.csv, "
          "decisao_blocos_faseD.txt e 24_comparacao_blocos_cv.png")
    print(f"AVISO: {config.AVISO_TESTE}; todas as métricas de teste são {LEITURA_NAO_INDEPENDENTE}.")
    print("\nCoeficientes e sinais esperados (H1, H5 e H8, todos negativos):")
    for c in coeficientes:
        if c["sinal_esperado"]:
            print(f"  {c['variante']:6s} {c['variavel']:22s} coef {c['coef_logistica_padronizado']:+.4f} "
                  f"({c['sinal_obtido']}) importância RF {c['importancia_rf']:.4f}  confere: {c['confere']}")

    descricao = gravar_modelo_final(decisao, escolhida["pipes"], escolhida["escolhas"], treino_d,
                                    escolhida["features"], notas_rf, notas_log)
    print(f"\nGravados: {config.MODELO_PRODUCAO_JOBLIB.name}, {config.MODELO_PRODUCAO_JSON.name} e "
          f"modelo_producao_resumo_faseD.csv (variante {descricao['variante']}, {len(descricao['variaveis'])} variáveis)")
    print(f"Hiperparâmetros: {descricao['hiperparametros']}")
    producao = joblib.load(config.MODELO_PRODUCAO_JOBLIB)
    politica_final(decisao, producao, teste_d)

    depois = sensibilidade.hashes()
    print("\nSHA-256 dos arquivos da Fase B DEPOIS:")
    for nome, h in depois.items():
        print(f"  {nome:34s} {h}  {'IGUAL' if h == antes[nome] else 'DIFERENTE'}")
    if depois != antes:
        parar("algum arquivo da Fase B mudou")
    sha_politica_depois = sha256_arquivo(politica_us2)
    print(f"  politica_alertas_teste.csv        {sha_politica_depois}  "
          f"{'IGUAL' if sha_politica_depois == sha_politica_antes else 'DIFERENTE'}")
    if sha_politica_depois != sha_politica_antes:
        parar("politica_alertas_teste.csv mudou")
    print("Confirmado: os três arquivos da Fase B e a política da US2 são idênticos antes e depois.")
    print(f"config.FEATURES_MODELO restaurada: {len(config.FEATURES_MODELO)} variáveis")


def main():
    analise = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analise.add_argument("--somente-r", action="store_true",
                         help="etapa 1: só a variante R (reprodução e modelo de produção), sem dado novo")
    argumentos = analise.parse_args()
    if argumentos.somente_r:
        somente_r()
    else:
        completo()


if __name__ == "__main__":
    main()
