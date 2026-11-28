"""Recalcula as métricas do teste com os modelos salvos (sem retreinar) e compara com a Fase B."""
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score,
                             mean_squared_error)

import config

TOL = config.TOLERANCIA_REPRODUCAO


@pytest.fixture(scope="module")
def previsoes(teste, modelos):
    pipes, base = modelos["pipelines"], modelos["baselines"]
    X = teste[config.FEATURES_MODELO]
    classe = {
        "baseline_maioria": np.full(len(teste), base["classe_majoritaria"]),
        "baseline_persistencia_sinal": (teste["acum12_passado"] > 0).astype(int).to_numpy(),
        "logistica": pipes["logistica"].predict(X),
        "rf_classificacao": pipes["rf_classificacao"].predict(X),
    }
    regressao = {
        "baseline_media": np.full(len(teste), base["media_alvo"]),
        "baseline_persistencia": teste["acum12_passado"].to_numpy(),
        "ridge": pipes["ridge"].predict(X),
        "rf_regressao": pipes["rf_regressao"].predict(X),
    }
    return classe, regressao


CLASSIFICACAO = [m for m, v in config.METRICAS_ESPERADAS_FASE_B.items() if "macro_f1" in v]
REGRESSAO = [m for m, v in config.METRICAS_ESPERADAS_FASE_B.items() if "rmse" in v]


def test_os_oito_modelos_estao_na_conferencia():
    assert len(CLASSIFICACAO) == 4 and len(REGRESSAO) == 4


@pytest.mark.parametrize("modelo", CLASSIFICACAO)
def test_rf01_macro_f1_e_acuracia_balanceada(teste, previsoes, modelo):
    y, p = teste["alvo_alta"], previsoes[0][modelo]
    esperado = config.METRICAS_ESPERADAS_FASE_B[modelo]
    assert f1_score(y, p, average="macro", labels=[0, 1], zero_division=0) == pytest.approx(esperado["macro_f1"], abs=TOL)
    assert balanced_accuracy_score(y, p) == pytest.approx(esperado["acuracia_balanceada"], abs=TOL)


@pytest.mark.parametrize("modelo", REGRESSAO)
def test_rf01_rmse(teste, previsoes, modelo):
    rmse = float(np.sqrt(mean_squared_error(teste["alvo_acum_12m"], previsoes[1][modelo])))
    assert rmse == pytest.approx(config.METRICAS_ESPERADAS_FASE_B[modelo]["rmse"], abs=TOL)


@pytest.mark.parametrize("modelo", list(config.ACURACIA_E_F1_ESPERADOS))
def test_rf02_acuracia_e_f1_da_classe_alta(teste, previsoes, modelo):
    y, p = teste["alvo_alta"], previsoes[0][modelo]
    acuracia, f1_alta = config.ACURACIA_E_F1_ESPERADOS[modelo]
    assert accuracy_score(y, p) == pytest.approx(acuracia, abs=TOL)
    assert f1_score(y, p, pos_label=1, zero_division=0) == pytest.approx(f1_alta, abs=TOL)


def test_rf02_tabela_gravada_pelo_script_12_confere(exigir):
    tabela = pd.read_csv(exigir("metricas_classificacao_completas.csv")).set_index("modelo")
    for modelo, (acuracia, f1_alta) in config.ACURACIA_E_F1_ESPERADOS.items():
        assert tabela.loc[modelo, "acuracia"] == pytest.approx(acuracia, abs=TOL)
        assert tabela.loc[modelo, "f1_alta"] == pytest.approx(f1_alta, abs=TOL)
