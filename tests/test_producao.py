"""Modelo de produção (Fase D, US1): só lê arquivos já gerados; nunca grava, move ou apaga nada em dados/."""
import hashlib
import importlib
import json

import joblib
import numpy as np
import pytest
from sklearn.metrics import f1_score, roc_auc_score

import config

HASHES_FASE_B = {
    config.TABELAS / "validacao_cruzada.csv": "eb77e6b6e01dcbc1433f09dca07742a67f3cc061799d5e930d44f5074d356582",
    config.TABELAS / "hiperparametros_escolhidos.csv": "4aae78b04a06b8842f38d330f71e32d5400d9474ff80098beab5d6de2ae4cf88",
    config.DADOS_PROCESSADOS / "modelos_treinados.joblib":
        "36cb1183033ac7228a5052fe30ac22441b816ee9ceda32ecca861af01f319c44",
}
VARIANTES = {"R": 15, "R+C": 17, "R+B": 17, "R+C+B": 19}
CAMPOS_JSON = {"variaveis", "variante", "hiperparametros", "origem", "modelo_final", "modelo_comparacao",
               "treino_sha256", "treino_linhas", "data_geracao"}
TOL = config.METRICAS_ESPERADAS_ROBUSTA["tolerancia"]


def exigir_producao():
    for caminho in (config.MODELO_PRODUCAO_JSON, config.MODELO_PRODUCAO_JOBLIB):
        if not caminho.exists():
            pytest.fail(f"{caminho.name} não encontrado: rode python src/21_avaliar_blocos.py --somente-r.",
                        pytrace=False)


@pytest.fixture(scope="module")
def descricao():
    exigir_producao()
    return json.loads(config.MODELO_PRODUCAO_JSON.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def producao():
    exigir_producao()
    return joblib.load(config.MODELO_PRODUCAO_JOBLIB)


@pytest.fixture(scope="module")
def teste_r(teste, dataset):
    colunas = ["mes"] + [c for c in config.FEATURES_MODELO_ROBUSTA if c not in teste.columns]
    return teste.merge(dataset[colunas], on="mes", how="left", validate="one_to_one")


@pytest.fixture(scope="module")
def treino_r(treino, dataset):
    colunas = ["mes"] + [c for c in config.FEATURES_MODELO_ROBUSTA if c not in treino.columns]
    return treino.merge(dataset[colunas], on="mes", how="left", validate="one_to_one")


def test_json_tem_todos_os_campos(descricao):
    assert CAMPOS_JSON <= set(descricao)
    assert descricao["modelo_final"] == "rf_classificacao"
    assert descricao["modelo_comparacao"] == "logistica"
    assert descricao["treino_linhas"] == config.TAMANHOS_ESPERADOS[0]
    assert set(descricao["hiperparametros"]) == {"rf_classificacao", "logistica"}


def test_variaveis_batem_com_a_variante_registrada_em_origem(descricao):
    variante = descricao["variante"]
    assert variante in VARIANTES and variante in descricao["origem"]
    variaveis = descricao["variaveis"]
    assert len(variaveis) == VARIANTES[variante] and len(set(variaveis)) == len(variaveis)
    assert variaveis[:len(config.FEATURES_PRODUCAO_BASE)] == config.FEATURES_PRODUCAO_BASE
    if variante == "R":
        assert variaveis == config.FEATURES_PRODUCAO_BASE


def test_json_e_joblib_descrevem_o_mesmo_modelo(descricao, producao):
    assert producao["variaveis"] == descricao["variaveis"]
    assert set(producao["pipelines"]) == {"rf_classificacao", "logistica"}
    assert producao["hiperparametros"] == descricao["hiperparametros"]
    for pipe in producao["pipelines"].values():
        assert list(pipe.named_steps) == ["padronizar", "modelo"]


def test_sha256_do_treino_confere(descricao, treino_r):
    avaliar = importlib.import_module("21_avaliar_blocos")
    assert descricao["treino_sha256"] == avaliar.sha256_treino(treino_r, descricao["variaveis"])


def test_variante_r_reproduz_o_rf_no_teste(descricao, producao, teste_r):
    if descricao["variante"] != "R":
        pytest.skip("o modelo final não é a variante R; as métricas de R estão em comparacao_blocos_faseD.csv")
    X, y = teste_r[descricao["variaveis"]], teste_r["alvo_alta"].astype(int)
    rf = producao["pipelines"]["rf_classificacao"]
    esperado = config.METRICAS_ESPERADAS_ROBUSTA["teste"]["rf_classificacao"]
    assert f1_score(y, rf.predict(X), average="macro", labels=[0, 1], zero_division=0) == \
        pytest.approx(esperado["macro_f1"], abs=TOL)
    assert roc_auc_score(y, rf.predict_proba(X)[:, 1]) == pytest.approx(esperado["auc_roc"], abs=TOL)


def test_variante_r_tem_previsoes_identicas_as_do_modelo_robusta_nos_33_meses(descricao, producao, teste_r):
    if descricao["variante"] != "R":
        pytest.skip("o modelo final não é a variante R")
    robusta = joblib.load(config.DADOS_PROCESSADOS / "modelos_treinados_robusta.joblib")
    assert len(teste_r) == config.TAMANHOS_ESPERADOS[1]
    X = teste_r[descricao["variaveis"]]
    for modelo in ("rf_classificacao", "logistica"):
        novo, antigo = producao["pipelines"][modelo], robusta["pipelines"][modelo]
        assert np.array_equal(novo.predict(X), antigo.predict(X))
        assert np.array_equal(novo.predict_proba(X), antigo.predict_proba(X))


def test_os_tres_arquivos_da_fase_b_nao_mudaram():
    for caminho, esperado in HASHES_FASE_B.items():
        assert hashlib.sha256(caminho.read_bytes()).hexdigest() == esperado, caminho.name


def test_lista_de_13_variaveis_da_fase_b_continua_intacta():
    assert len(config.FEATURES_MODELO) == 13
    assert config.FEATURES_MODELO_ROBUSTA == config.FEATURES_MODELO + ["robusta_usd_kg_var6m",
                                                                       "robusta_usd_kg_var12m"]
    assert config.FEATURES_PRODUCAO_BASE == config.FEATURES_MODELO_ROBUSTA and len(config.FEATURES_PRODUCAO_BASE) == 15


def test_resumo_do_modelo_de_producao_bate_com_o_json(descricao):
    import pandas as pd
    caminho = config.TABELAS / "modelo_producao_resumo_faseD.csv"
    if not caminho.exists():
        pytest.fail(f"{caminho.name} não encontrado: rode python src/21_avaliar_blocos.py.", pytrace=False)
    resumo = pd.read_csv(caminho, dtype=str)
    assert list(resumo.columns) == ["item", "modelo", "nome", "valor"]
    assert "data_geracao" not in set(resumo["nome"])
    variaveis = resumo[resumo["item"] == "variavel"]["nome"].tolist()
    assert variaveis == descricao["variaveis"]
    for modelo, params in descricao["hiperparametros"].items():
        linhas = resumo[(resumo["item"] == "hiperparametro") & (resumo["modelo"] == modelo)].set_index("nome")["valor"]
        assert {k: str(v) for k, v in params.items()} == linhas.to_dict()
    meta = resumo[resumo["item"] == "metadado"].set_index("nome")["valor"]
    for campo in ("variante", "origem", "modelo_final", "modelo_comparacao", "treino_sha256", "treino_linhas"):
        assert meta[campo] == str(descricao[campo])


def test_decisao_gravada_bate_com_as_variaveis_do_json(descricao):
    texto = (config.TABELAS / "decisao_blocos_faseD.txt").read_text(encoding="utf-8")
    assert f"Decisão: {descricao['variante']} " in texto
    assert descricao["variaveis"] == config.VARIANTES_BLOCOS[descricao["variante"]]


def test_politica_da_us2_continua_intacta_e_final_so_existe_se_a_producao_nao_for_r(descricao):
    final = config.TABELAS / "politica_alertas_teste_final.csv"
    assert (config.TABELAS / "politica_alertas_teste.csv").exists()
    assert final.exists() == (descricao["variante"] != "R")