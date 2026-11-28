import pandas as pd

import config


def indice_mes(data):
    return data.year * 12 + data.month


def test_tamanhos_do_treino_e_do_teste(treino, teste):
    assert (len(treino), len(teste)) == config.TAMANHOS_ESPERADOS == (72, 33)


def test_periodos_do_treino_e_do_teste(treino, teste):
    assert (treino["mes"].min(), treino["mes"].max()) == (pd.Timestamp("2016-01-01"), pd.Timestamp("2021-12-01"))
    assert (teste["mes"].min(), teste["mes"].max()) == (pd.Timestamp("2023-01-01"), pd.Timestamp("2025-09-01"))


def test_meses_consecutivos_sem_buracos(treino, teste):
    for parte in (treino, teste):
        passos = parte["mes"].map(indice_mes).diff().dropna()
        assert (passos == 1).all()


def test_intervalo_de_12_meses_entre_treino_e_teste(treino, teste):
    meses_no_meio = indice_mes(teste["mes"].min()) - indice_mes(treino["mes"].max()) - 1
    assert meses_no_meio == config.GAP_MESES == 12


def test_sem_sobreposicao_de_datas(treino, teste):
    assert set(treino["mes"]).isdisjoint(teste["mes"])
    assert treino["mes"].max() < teste["mes"].min()


def test_alvo_do_treino_nao_alcanca_o_teste(treino, teste):
    ultimo_mes_coberto = treino["mes"].max() + pd.DateOffset(months=12)
    assert ultimo_mes_coberto < teste["mes"].min()
