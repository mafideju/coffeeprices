"""Regra "as-of" da Conab (US3): só entra no mês o levantamento já divulgado até o último dia dele.

Tudo com tabelas sintéticas; nenhum arquivo de dados/ é lido ou gravado.
"""
import numpy as np
import pandas as pd
import pytest

import conab_asof


def levantamento(safra, lev, data, total=3000.0, total_ant=2800.0, arabica=2000.0, arabica_ant=1900.0,
                 conilon=None, conferido="sim"):
    conilon = total - arabica if conilon is None else conilon
    return {
        "safra": safra, "levantamento": lev, "data_divulgacao": data, "data_aproximada": "não",
        "prod_total": total, "prod_total_anterior": total_ant,
        "prod_arabica": arabica, "prod_arabica_anterior": arabica_ant,
        "prod_conilon": conilon, "prod_conilon_anterior": total_ant - arabica_ant,
        "prod_ba_total": 200.0, "prod_ba_total_anterior": 190.0,
        "prod_ba_arabica": 150.0, "prod_ba_arabica_anterior": 140.0,
        "url": "x", "pagina": 1, "sha256_pdf": "abc", "conferido": conferido,
    }


def tabela(*linhas):
    return pd.DataFrame(list(linhas))


def meses(*textos):
    return pd.to_datetime(list(textos))


# ---------- regra as-of ----------

def test_divulgado_no_ultimo_dia_do_mes_entra():
    t = tabela(levantamento(2016, 1, "2016-01-31"))
    r = conab_asof.variaveis_conab(meses("2016-01-01"), t)
    assert r.loc[0, "conab_safra_ref"] == 2016 and r.loc[0, "conab_lev_ref"] == 1


def test_divulgado_no_dia_1_do_mes_seguinte_nao_entra():
    t = tabela(levantamento(2016, 1, "2016-02-01"))
    r = conab_asof.variaveis_conab(meses("2016-01-01", "2016-02-01"), t)
    assert pd.isna(r.loc[0, "conab_lev_ref"])
    assert r.loc[1, "conab_lev_ref"] == 1


def test_mes_antes_do_primeiro_levantamento_fica_ausente():
    t = tabela(levantamento(2016, 1, "2016-03-10"))
    r = conab_asof.variaveis_conab(meses("2016-01-01", "2016-02-01"), t)
    for coluna in ["conab_var_prod_total", "conab_bienal_arabica", "conab_safra_ref", "conab_lev_ref",
                   "conab_data_divulgacao_ref", "conab_meses_desde_divulgacao"]:
        assert r[coluna].isna().all(), coluna


def test_dois_levantamentos_no_mesmo_mes_vale_o_de_maior_data():
    t = tabela(levantamento(2016, 1, "2016-05-05", total=3000.0),
               levantamento(2016, 2, "2016-05-24", total=3300.0))
    r = conab_asof.variaveis_conab(meses("2016-05-01"), t)
    assert r.loc[0, "conab_lev_ref"] == 2
    assert r.loc[0, "conab_var_prod_total"] == pytest.approx(100 * (3300.0 / 2800.0 - 1))


def test_empate_de_data_decide_por_safra_e_levantamento():
    t = tabela(levantamento(2016, 1, "2016-05-05", total=3000.0),
               levantamento(2016, 2, "2016-05-05", total=3300.0))
    r = conab_asof.variaveis_conab(meses("2016-05"), t)
    assert r.loc[0, "conab_lev_ref"] == 2


def test_alterar_levantamento_futuro_nao_muda_meses_anteriores():
    base = [levantamento(2016, 1, "2016-01-20", total=3000.0), levantamento(2016, 2, "2016-05-24", total=3300.0)]
    alterada = [base[0], levantamento(2016, 2, "2016-05-24", total=9999.0, arabica=1.0)]
    m = meses("2016-01-01", "2016-02-01", "2016-04-01", "2016-05-01")
    a = conab_asof.variaveis_conab(m, tabela(*base))
    b = conab_asof.variaveis_conab(m, tabela(*alterada))
    pd.testing.assert_frame_equal(a.iloc[:3], b.iloc[:3])
    assert a.loc[3, "conab_var_prod_total"] != b.loc[3, "conab_var_prod_total"]


def test_variavel_so_usa_levantamentos_divulgados_ate_o_mes():
    t = tabela(levantamento(2016, 1, "2016-01-20"), levantamento(2016, 3, "2016-09-21", total=4000.0))
    r = conab_asof.variaveis_conab(meses("2016-08-01"), t)
    assert r.loc[0, "conab_lev_ref"] == 1


# ---------- definição das variáveis ----------

def test_var_prod_total_e_100_vezes_razao_menos_um():
    t = tabela(levantamento(2016, 1, "2016-01-20", total=2940.0, total_ant=3000.0))
    r = conab_asof.variaveis_conab(meses("2016-01-01"), t)
    assert r.loc[0, "conab_var_prod_total"] == pytest.approx(-2.0)


@pytest.mark.parametrize("atual,anterior,esperado", [(2000.0, 1900.0, 1), (1800.0, 1900.0, -1), (1900.0, 1900.0, 0)])
def test_bienal_arabica_sinal(atual, anterior, esperado):
    t = tabela(levantamento(2016, 1, "2016-01-20", arabica=atual, arabica_ant=anterior))
    r = conab_asof.variaveis_conab(meses("2016-01-01"), t)
    assert r.loc[0, "conab_bienal_arabica"] == esperado


def test_meses_desde_divulgacao_em_meses_de_calendario():
    t = tabela(levantamento(2016, 4, "2016-12-22"))
    r = conab_asof.variaveis_conab(meses("2016-12-01", "2017-01-01", "2017-06-01", "2017-07-01"), t)
    assert list(r["conab_meses_desde_divulgacao"]) == [0, 1, 6, 7]


def test_meses_desde_divulgacao_ignora_o_dia():
    t = tabela(levantamento(2016, 1, "2016-01-31"))
    r = conab_asof.variaveis_conab(meses("2016-02-01"), t)
    assert r.loc[0, "conab_meses_desde_divulgacao"] == 1


def test_data_divulgacao_ref_devolvida():
    t = tabela(levantamento(2016, 1, "2016-01-20"))
    r = conab_asof.variaveis_conab(meses("2016-03-01"), t)
    assert pd.Timestamp(r.loc[0, "conab_data_divulgacao_ref"]) == pd.Timestamp("2016-01-20")


def test_so_dado_conferido_entra():
    t = tabela(levantamento(2016, 1, "2016-01-20", conferido="não"))
    with pytest.raises(ValueError, match="conferido"):
        conab_asof.variaveis_conab(meses("2016-01-01"), t)


# ---------- validações ----------

def regra(v, nome):
    return v[v["regra"] == nome]


def test_validacao_colunas():
    v = conab_asof.validar_levantamentos(tabela(levantamento(2016, 1, "2016-01-20")))
    assert list(v.columns) == ["regra", "safra", "levantamento", "valor", "limite", "resultado"]


def test_soma_no_limite_de_1_0_passa():
    t = tabela(levantamento(2016, 1, "2016-01-20", total=3000.0, arabica=2000.0, conilon=1001.0))
    v = regra(conab_asof.validar_levantamentos(t), "soma_arabica_conilon")
    assert v["resultado"].iloc[0] == "ok"


def test_soma_acima_do_limite_falha():
    t = tabela(levantamento(2016, 1, "2016-01-20", total=3000.0, arabica=2000.0, conilon=1001.01))
    v = regra(conab_asof.validar_levantamentos(t), "soma_arabica_conilon")
    assert v["resultado"].iloc[0] == "falha"
    assert v["valor"].iloc[0] == pytest.approx(1.01)


def test_soma_abaixo_do_total_tambem_conta_em_modulo():
    t = tabela(levantamento(2016, 1, "2016-01-20", total=3000.0, arabica=2000.0, conilon=998.5))
    v = regra(conab_asof.validar_levantamentos(t), "soma_arabica_conilon")
    assert v["resultado"].iloc[0] == "falha"


def test_datas_em_ordem_por_safra_e_levantamento():
    t = tabela(levantamento(2016, 1, "2016-01-20"), levantamento(2016, 2, "2016-05-24"))
    assert (regra(conab_asof.validar_levantamentos(t), "datas_em_ordem")["resultado"] == "ok").all()


def test_datas_fora_de_ordem_falham():
    t = tabela(levantamento(2016, 1, "2016-05-24"), levantamento(2016, 2, "2016-01-20"))
    v = regra(conab_asof.validar_levantamentos(t), "datas_em_ordem")
    assert (v["resultado"] == "falha").any()


def test_ordem_nao_depende_da_ordem_das_linhas_na_tabela():
    t = tabela(levantamento(2016, 2, "2016-05-24"), levantamento(2016, 1, "2016-01-20"))
    v = regra(conab_asof.validar_levantamentos(t), "datas_em_ordem")
    assert (v["resultado"] == "ok").all()


def test_revisao_do_valor_anterior_so_relata():
    t = tabela(levantamento(2016, 4, "2016-12-22", total=3000.0),
               levantamento(2017, 1, "2017-01-17", total=3500.0, total_ant=3050.0))
    v = regra(conab_asof.validar_levantamentos(t), "revisao_anterior")
    assert len(v) == 1
    assert v["resultado"].iloc[0] == "relato"
    assert v["valor"].iloc[0] == pytest.approx(50.0)


def test_revisao_igual_nao_e_falha():
    t = tabela(levantamento(2016, 4, "2016-12-22", total=3000.0),
               levantamento(2017, 1, "2017-01-17", total=3500.0, total_ant=3000.0))
    v = regra(conab_asof.validar_levantamentos(t), "revisao_anterior")
    assert v["valor"].iloc[0] == pytest.approx(0.0)
    assert "falha" not in set(v["resultado"])


def test_levantamentos_faltantes_listados():
    t = tabela(levantamento(2016, 1, "2016-01-20"), levantamento(2016, 3, "2016-09-21"),
               levantamento(2016, 4, "2016-12-22"))
    v = regra(conab_asof.validar_levantamentos(t), "levantamento_faltante")
    assert list(zip(v["safra"], v["levantamento"])) == [(2016, 2)]
    assert (v["resultado"] == "relato").all()


def test_faltante_so_dentro_do_periodo_coberto():
    t = tabela(levantamento(2016, 3, "2016-09-21"), levantamento(2016, 4, "2016-12-22"),
               levantamento(2017, 1, "2017-01-17"))
    v = regra(conab_asof.validar_levantamentos(t), "levantamento_faltante")
    assert len(v) == 0


def test_linha_nao_conferida_falha():
    t = tabela(levantamento(2016, 1, "2016-01-20", conferido="não"), levantamento(2016, 2, "2016-05-24"))
    v = regra(conab_asof.validar_levantamentos(t), "conferido")
    assert (v["resultado"] == "falha").sum() == 1
    assert v.loc[v["resultado"] == "falha", "levantamento"].iloc[0] == 1


def test_todas_conferidas_passa():
    t = tabela(levantamento(2016, 1, "2016-01-20"), levantamento(2016, 2, "2016-05-24"))
    v = regra(conab_asof.validar_levantamentos(t), "conferido")
    assert (v["resultado"] == "ok").all()


def test_chave_duplicada_falha():
    t = tabela(levantamento(2016, 1, "2016-01-20"), levantamento(2016, 1, "2016-01-21"))
    v = regra(conab_asof.validar_levantamentos(t), "chave_unica")
    assert (v["resultado"] == "falha").any()


# ---------- H5: trocas de sinal ----------

@pytest.mark.parametrize("serie,esperado", [
    ([1.0, 2.0, 3.0], 0),
    ([1.0, -2.0, -3.0], 1),
    ([1.0, -1.0, 1.0, -1.0], 3),
    ([-5.0, 4.0, 3.0, -2.0, 1.0], 3),
    ([], 0),
    ([2.0], 0),
])
def test_trocas_de_sinal(serie, esperado):
    assert conab_asof.trocas_de_sinal(pd.Series(serie, dtype=float)) == esperado


def test_variacao_zero_nao_conta_como_troca():
    assert conab_asof.trocas_de_sinal(pd.Series([1.0, 0.0, 1.0])) == 0
    assert conab_asof.trocas_de_sinal(pd.Series([0.0, 0.0, 0.0])) == 0
    assert conab_asof.trocas_de_sinal(pd.Series([1.0, 0.0, -1.0])) == 1


def test_trocas_de_sinal_ignora_ausentes():
    assert conab_asof.trocas_de_sinal(pd.Series([1.0, np.nan, -1.0])) == 1


# ---- dado real da US5 (T061, só leitura): dataset_mensal_faseD.csv ----

def _dataset_fase_d():
    import config as _config
    caminho = _config.ARQ_DATASET_FASE_D
    if not caminho.exists():
        pytest.fail(f"{caminho.name} não encontrado: rode python src/19_dataset_faseD.py.", pytrace=False)
    original = pd.read_csv(_config.DADOS_PROCESSADOS / "dataset_mensal.csv", dtype=str)
    novo = pd.read_csv(caminho, dtype=str)
    return original, novo


def test_dataset_faseD_tem_as_129_linhas_e_as_colunas_antigas_identicas():
    original, novo = _dataset_fase_d()
    assert len(novo) == 129 and novo["mes"].iloc[0] == "2016-01-01" and novo["mes"].iloc[-1] == "2026-09-01"
    assert list(novo.columns[:len(original.columns)]) == list(original.columns)
    antigas = novo[list(original.columns)]
    assert (antigas.fillna("<a>").to_numpy(dtype=object) == original.fillna("<a>").to_numpy(dtype=object)).all()


def test_sc_d04_nenhum_mes_usa_levantamento_divulgado_depois_dele():
    _, novo = _dataset_fase_d()
    mes = pd.to_datetime(novo["mes"])
    divulgacao = pd.to_datetime(novo["conab_data_divulgacao_ref"])
    assert (divulgacao <= mes + pd.offsets.MonthEnd(0)).all()


def test_colunas_auxiliares_da_conab_nunca_entram_em_modelo():
    import config as _config
    auxiliares = set(_config.COLUNAS_AUXILIARES_CONAB)
    listas = [_config.FEATURES_MODELO, _config.FEATURES_PRODUCAO_BASE, *_config.VARIANTES_BLOCOS.values()]
    assert all(not (auxiliares & set(lista)) for lista in listas)


def test_bienal_arabica_usa_o_levantamento_anterior_da_mesma_safra_quando_falta_o_anterior():
    import conab_asof as ca
    base = {"data_aproximada": "não", "conferido": "sim", "prod_total": 100.0, "prod_total_anterior": 100.0}
    t = pd.DataFrame([
        {**base, "safra": 2021, "levantamento": 1, "data_divulgacao": "2021-01-10", "prod_arabica": 30.0, "prod_arabica_anterior": 48.0},
        {**base, "safra": 2021, "levantamento": 2, "data_divulgacao": "2021-05-10", "prod_arabica": 33.0, "prod_arabica_anterior": np.nan},
    ])
    v = ca.variaveis_conab(["2021-06-01"], t)
    assert v["conab_bienal_arabica"].iloc[0] == -1.0