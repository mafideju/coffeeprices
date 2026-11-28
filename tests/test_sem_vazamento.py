"""Nenhuma variável do modelo pode usar dado posterior ao mês da previsão."""
import re

import numpy as np
import pandas as pd
import pytest

import config

ALVOS = {"alvo_alta", "alvo_acum_12m"}
DEFASAGEM_MINIMA_ONI = 2


def maximo_diferenca(esperado, obtido):
    valido = esperado.notna()
    assert valido.sum() > 0
    return float((esperado[valido] - obtido[valido]).abs().max())


def test_modelo_tem_13_variaveis_sem_alvo_nem_colunas_brutas():
    features = config.FEATURES_MODELO
    assert len(features) == len(set(features)) == 13
    assert not ALVOS & set(features)
    assert not {"oni", "chuva_mm_dia", "temp_min_c", "periodo"} & set(features)


def test_oni_com_defasagem_minima_de_2_meses():
    oni = [f for f in config.FEATURES_MODELO if f.startswith("oni")]
    assert oni
    for nome in oni:
        achado = re.fullmatch(r"oni_l(\d+)", nome)
        assert achado, f"{nome}: o ONI só entra com defasagem (oni_lN)"
        assert int(achado.group(1)) >= DEFASAGEM_MINIMA_ONI


@pytest.mark.parametrize("variavel", config.FEATURES_MODELO)
def test_variavel_so_usa_dados_ate_o_mes(dataset, variavel):
    d = dataset
    defasada = re.fullmatch(r"(oni|chuva_anom|tempmin_anom)_l(\d+)", variavel)
    variacao = re.fullmatch(r"(cambio_medio|arabica_usd_kg)_var(\d+)m", variavel)
    if defasada:
        base, k = defasada.group(1), int(defasada.group(2))
        assert k >= 1
        esperado = d[base].shift(k)  # valor de k meses atrás
    elif variacao:
        base, k = variacao.group(1), int(variacao.group(2))
        esperado = (d[base] / d[base].shift(k) - 1) * 100  # só o mês e k meses atrás
    elif variavel == "acum12_passado":
        k = 12
        esperado = ((1 + d["variacao_mensal"] / 100).rolling(12).apply(np.prod, raw=True) - 1) * 100
    elif variavel in ("mes_sen", "mes_cos"):
        angulo = 2 * np.pi * d["mes"].dt.month / 12
        esperado = np.sin(angulo) if variavel == "mes_sen" else np.cos(angulo)
    else:
        pytest.fail(f"{variavel}: variável sem regra de checagem de vazamento; acrescente a regra")
    assert maximo_diferenca(esperado, d[variavel]) < 1e-9


def test_alvo_e_o_acumulado_dos_12_meses_seguintes(dataset):
    d = dataset
    # o alvo do mês t é a variação acumulada que o dado "passado" mostra 12 meses depois
    assert maximo_diferenca(d["acum12_passado"].shift(-12), d["alvo_acum_12m"]) < 1e-9
    com_alvo = d[d["alvo_acum_12m"].notna()]
    assert ((com_alvo["alvo_acum_12m"] > 0).astype(int) == com_alvo["alvo_alta"]).all()


def test_treino_e_teste_vem_do_dataset(dataset, treino, teste):
    colunas = config.FEATURES_MODELO + ["alvo_alta", "alvo_acum_12m"]
    juntos = pd.concat([treino, teste]).set_index("mes")[colunas]
    original = dataset.set_index("mes").loc[juntos.index, colunas]
    pd.testing.assert_frame_equal(juntos, original, check_exact=False, atol=1e-9)
