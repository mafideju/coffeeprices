"""Regra de decisão dos blocos (seção 3.3 do pré-registro): função pura, só notas de CV."""
import inspect

import pytest

import blocos
import config


def notas(r, c, b, cb):
    return {"R": r, "R+C": c, "R+B": b, "R+C+B": cb}


def test_nenhum_bloco_passando_fica_em_r():
    d = blocos.decidir(notas(0.60, 0.62, 0.61, 0.63))
    assert d["variante"] == "R" and d["blocos"] == []


def test_diferenca_exatamente_igual_a_tolerancia_nao_entra():
    assert blocos.decidir(notas(0.60, 0.63, 0.60, 0.60))["variante"] == "R"
    assert blocos.decidir(notas(0.60, 0.60, 0.63, 0.60))["variante"] == "R"


def test_logo_acima_da_tolerancia_entra():
    assert blocos.decidir(notas(0.60, 0.6301, 0.60, 0.60))["variante"] == "R+C"
    assert blocos.decidir(notas(0.60, 0.60, 0.6301, 0.60))["variante"] == "R+B"


def test_so_c_passa():
    d = blocos.decidir(notas(0.60, 0.70, 0.62, 0.75))
    assert d["variante"] == "R+C" and d["blocos"] == ["C"]


def test_so_b_passa():
    d = blocos.decidir(notas(0.60, 0.62, 0.70, 0.75))
    assert d["variante"] == "R+B" and d["blocos"] == ["B"]


def test_r_mais_c_mais_b_ignora_se_so_um_bloco_passa_mesmo_com_nota_maior():
    assert blocos.decidir(notas(0.60, 0.70, 0.62, 0.90))["variante"] == "R+C"


def test_dois_passam_e_combinado_supera_o_melhor_isolado_em_mais_de_a_tolerancia():
    d = blocos.decidir(notas(0.50, 0.60, 0.58, 0.70))
    assert d["variante"] == "R+C+B" and d["blocos"] == ["C", "B"]


def test_dois_passam_e_combinado_supera_o_isolado_exatamente_pela_tolerancia_nao_fica():
    d = blocos.decidir(notas(0.50, 0.60, 0.58, 0.63))
    assert d["variante"] == "R+C"


def test_dois_passam_combinado_nao_supera_fica_o_isolado_de_maior_nota():
    assert blocos.decidir(notas(0.50, 0.60, 0.58, 0.61))["variante"] == "R+C"
    assert blocos.decidir(notas(0.50, 0.58, 0.60, 0.61))["variante"] == "R+C"  # diferença de 0,02: fica R+C


def test_diferenca_entre_c_e_b_exatamente_0_03_fica_r_mais_c_mesmo_com_b_maior():
    d = blocos.decidir(notas(0.50, 0.60, 0.63, 0.64))
    assert d["variante"] == "R+C"


def test_b_acima_de_c_por_mais_de_a_tolerancia_fica_r_mais_b():
    d = blocos.decidir(notas(0.50, 0.60, 0.6301, 0.64))
    assert d["variante"] == "R+B" and d["blocos"] == ["B"]


def test_c_acima_de_b_fica_r_mais_c():
    assert blocos.decidir(notas(0.50, 0.70, 0.60, 0.71))["variante"] == "R+C"


def test_devolve_variante_blocos_e_motivo():
    d = blocos.decidir(notas(0.60, 0.62, 0.61, 0.63))
    assert set(d) == {"variante", "blocos", "motivo"}
    assert isinstance(d["motivo"], str) and d["motivo"]


def test_tolerancia_padrao_e_a_da_constituicao():
    assert config.TOLERANCIA_BLOCOS == pytest.approx(0.03) == pytest.approx(config.TOLERANCIA_MACRO_F1)


def test_tolerancia_pode_ser_informada():
    assert blocos.decidir(notas(0.60, 0.65, 0.60, 0.60), tolerancia=0.10)["variante"] == "R"
    assert blocos.decidir(notas(0.60, 0.65, 0.60, 0.60), tolerancia=0.03)["variante"] == "R+C"


def test_nota_faltando_ou_invalida_e_erro():
    with pytest.raises(ValueError):
        blocos.decidir({"R": 0.6, "R+C": 0.6, "R+B": 0.6})
    with pytest.raises(ValueError):
        blocos.decidir(notas(0.6, float("nan"), 0.6, 0.6))


def test_assinatura_so_recebe_notas_de_cv_e_tolerancia():
    parametros = list(inspect.signature(blocos.decidir).parameters)
    assert parametros == ["notas", "tolerancia"]
    for proibido in ("teste", "logistica", "regressao", "rmse", "metricas"):
        assert not any(proibido in p for p in parametros)


def test_decisao_nao_depende_de_chaves_extras_da_logistica_ou_do_teste():
    base = notas(0.60, 0.70, 0.62, 0.75)
    com_extras = dict(base, logistica=0.99, teste=0.99)
    assert blocos.decidir(base) == blocos.decidir(com_extras)


def test_texto_da_decisao_traz_notas_regra_e_decisao():
    n = notas(0.60, 0.62, 0.61, 0.63)
    texto = blocos.texto_da_decisao(n, blocos.decidir(n))
    for esperado in ("0.6000", "R+C+B", "Decisão: R", "tolerância", "seção 3.3"):
        assert esperado in texto


# ---------- listas de variáveis ----------

def test_quatro_variantes_com_as_variaveis_do_pre_registro():
    v = config.VARIANTES_BLOCOS
    assert list(v) == ["R", "R+C", "R+B", "R+C+B"]
    assert v["R"] == config.FEATURES_PRODUCAO_BASE and len(v["R"]) == 15
    assert v["R+C"] == v["R"] + ["conab_var_prod_total", "conab_bienal_arabica"]
    assert v["R+B"] == v["R"] + ["chuva_anom_ba_l3", "chuva_anom_ba_l6"]
    assert v["R+C+B"] == v["R"] + config.FEATURES_BLOCO_C + config.FEATURES_BLOCO_B


def test_nenhuma_coluna_auxiliar_da_conab_entra_em_modelo():
    auxiliares = set(config.COLUNAS_AUXILIARES_CONAB)
    assert auxiliares == {"conab_safra_ref", "conab_lev_ref", "conab_data_divulgacao_ref",
                          "conab_meses_desde_divulgacao"}
    listas = [config.FEATURES_MODELO, config.FEATURES_MODELO_ROBUSTA, config.FEATURES_PRODUCAO_BASE,
              config.FEATURES_BLOCO_C, config.FEATURES_BLOCO_B, *config.VARIANTES_BLOCOS.values()]
    for lista in listas:
        assert not auxiliares & set(lista)


def test_listas_da_fase_b_e_c_nao_mudaram():
    assert len(config.FEATURES_MODELO) == 13 and len(config.FEATURES_MODELO_ROBUSTA) == 15
    assert config.FEATURES_MODELO_ROBUSTA[:13] == config.FEATURES_MODELO


def test_variaveis_da_variante():
    assert blocos.variaveis_da_variante("R+C+B") == config.VARIANTES_BLOCOS["R+C+B"]
