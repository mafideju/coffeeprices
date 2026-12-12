"""Testes da leitura das tabelas de produção da Conab (T034) e da conferência automática, com texto sintético."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import conab_extracao as ce  # noqa: E402

TOTAL = """Tabela 4 – Café total (arábica e conilon) - Comparativo de área em produção, produtividade e produção
ÁREA EM PRODUÇÃO (ha) PRODUTIVIDADE (sc/ha) PRODUÇÃO (mil sc)
NORDESTE 141.641,0 130.424,0 (7,9) 23,71 34,57 45,8 3.358,0 4.509,0 34,3
BA 141.641,0 130.424,0 (7,9) 23,71 34,57 45,8 3.358,0 4.509,0 34,3
Cerrado 9.670,0 11.306,0 16,9 29,78 44,40 49,1 288,0 502,0 74,3
BRASIL 1.863.125,8 1.880.931,8 1,0 24,14 30,86 27,8 44.970,0 58.043,6 29,1
Fonte: Conab."""

ARABICA = """Tabela 5 – Café arábica - Comparativo de área em produção, produtividade e produção
BA 94.871,0 94.312,0 (0,6) 10,31 18,42 78,7 978,0 1.737,0 77,6
BRASIL 1.537.520,0 1.500.000,0 3,8 23,12 27,15 17,4 34.249,1 41.744,8 21,9"""

CONILON = """Tabela 6 – Café conilon - Comparativo de área em produção, produtividade e produção
BA 1.000,0 1.000,0 - 10,00 10,00 - 100,0 100,0 -
BRASIL 381.584,8 378.624,8 (0,8) 28,10 33,53 19,4 10.720,9 12.696,6 18,4"""

CABECALHO_FAIXA = "Tabela 21 – Comparativo de área em produção, produtividade e produção – Café total\n(arábica e conilon)\n"


def test_numero_formato_brasileiro():
    assert ce.numero("1.863.125,8") == 1863125.8
    assert ce.numero("(0,7)") == -0.7
    assert ce.numero("45,8") == 45.8
    assert ce.numero("-") is None
    assert ce.numero("abc") is None


def test_classificar_especie():
    assert ce.classificar_especie("Tabela 4 – Café total (arábica e conilon) - Comparativo") == "total"
    assert ce.classificar_especie("TABELA 2 – COMPARATIVO DE ÁREA EM PRODUÇÃO ... DE CAFÉ TOTAL") == "total"
    assert ce.classificar_especie("TABELA 5 – CAFÉ ARÁBICA - COMPARATIVO") == "arabica"
    assert ce.classificar_especie("Tabela 6 – Café conilon - Comparativo") == "conilon"
    assert ce.classificar_especie("Tabela 21 – Comparativo ... – Café", "(arábica e conilon)") == "total"
    assert ce.classificar_especie("Tabela 9 – sem espécie") is None


def test_extrai_as_tres_tabelas_e_as_posicoes_de_producao():
    achados, problemas = ce.extrair_do_texto([TOTAL, ARABICA + "\n" + CONILON])
    assert problemas == []
    assert achados[("total", "BRASIL")]["anterior"] == 44970.0
    assert achados[("total", "BRASIL")]["atual"] == 58043.6
    assert achados[("total", "BA")]["atual"] == 4509.0
    assert achados[("arabica", "BA")]["atual"] == 1737.0
    assert achados[("conilon", "BRASIL")]["pagina"] == 2
    assert achados[("total", "BA")]["pagina"] == 1


def test_titulo_quebrado_em_duas_linhas_e_grafico_no_meio():
    texto = ("Tabela 4 – Café total (arábica e conilon) - Comparativo de área em\n"
             "produção, produtividade e produção\n"
             "Gráfico 9 – Produção total de café\n"
             "BA 1,0 2,0 3,0 4,0 5,0 6,0 7,0 8,0 9,0\n"
             "BRASIL 1,0 2,0 3,0 4,0 5,0 6,0 7,5 8,5 13,3")
    achados, _ = ce.extrair_do_texto([texto])
    assert achados[("total", "BRASIL")]["atual"] == 8.5


def test_tabela_de_formacao_nao_e_lida():
    texto = ("Tabela 1 - Café total (arábica e conilon) - Comparativo de área em formação, em produção e total\n"
             "BRASIL 318.917,0 277.271,0 (13,1) 1.812.909,0 1.884.671,0 4,0 2.131.826,0 2.161.942,0 1,4")
    achados, problemas = ce.extrair_do_texto([texto])
    assert achados == {}
    assert any("não encontrada" in p for p in problemas)


def test_faixa_usa_ponto_medio_e_anterior_antes_da_faixa():
    texto = (CABECALHO_FAIXA +
             "BA 143.939,0 147.656,5 2,6 16,47 15,94 16,86 (3,20) 2,3 2.371,3 2.353,7 2.489,1 (0,7) 5,0\n"
             "BRASIL 1.947.199,8 1.935.120,0 (0,6) 23,29 22,79 24,09 (2,10) 3,4 45.341,6 44.109,6 46.611,2 (2,7) 2,8")
    achados, problemas = ce.extrair_do_texto([texto])
    br = achados[("total", "BRASIL")]
    assert br["anterior"] == 45341.6
    assert br["atual"] == pytest.approx((44109.6 + 46611.2) / 2)
    assert br["regra"] == "faixa (ponto médio)"
    assert not any("BRASIL da tabela total" in p for p in problemas)


def test_faixa_com_uma_coluna_a_menos_ainda_le_o_bloco_de_producao():
    texto = (CABECALHO_FAIXA +
             "BRASIL 1.537.520,0 3,8 23,12 27,15 28,98 17,4 25,4 34.249,1 41.744,8 44.554,5 21,9 30,1")
    achados, _ = ce.extrair_do_texto([texto])
    assert achados[("total", "BRASIL")]["anterior"] == 34249.1
    assert achados[("total", "BRASIL")]["atual"] == pytest.approx((41744.8 + 44554.5) / 2)


def test_faixa_com_variacao_que_nao_bate_nao_e_lida():
    texto = CABECALHO_FAIXA + "BRASIL 1,0 2,0 3,0 4,0 5,0 6,0 7,0 8,0 100,0 200,0 300,0 (2,7) 2,8"
    achados, problemas = ce.extrair_do_texto([texto])
    assert ("total", "BRASIL") not in achados
    assert any("sem leitura segura" in p for p in problemas)


def test_colunas_excedentes_com_as_9_primeiras_consistentes():
    texto = ("TABELA 5 – CAFÉ ARÁBICA - COMPARATIVO DE ÁREA EM PRODUÇÃO, PRODUTIVIDADE E PRODUÇÃO\n"
             "BRASIL 1.433,5 1.452,1 1,3 21,9 22,3 1,8 31.437,3 32.410,2 3,1 29.719,3 32.990,5 (39,1) (1,4)")
    achados, _ = ce.extrair_do_texto([texto])
    a = achados[("arabica", "BRASIL")]
    assert (a["anterior"], a["atual"]) == (31437.3, 32410.2)
    assert a["regra"].startswith("9 colunas")


def test_digitos_separados_por_espaco_sao_juntados():
    assert ce.juntar_digitos_separados("( 0,2) 2 3,29 2 2,78 ( 2,2) 1 ,6 0 ,3") == "(0,2) 23,29 22,78 (2,2) 1,6 0,3"
    texto = ("Tabela 21 – Comparativo de área em produção, produtividade e produção – Café total\n"
             "BRASIL 1.947.199,8 1.942.391,9 ( 0,2) 2 3,29 2 2,78 ( 2,2) 45.341,8 44.251,6 ( 2,4)")
    achados, problemas = ce.extrair_do_texto([texto])
    assert achados[("total", "BRASIL")]["atual"] == 44251.6
    assert not any("lida, mas" in p for p in problemas)


def test_rotulo_brasil_sobreposto_ao_rodape():
    texto = (CABECALHO_FAIXA +
             "FoBnRtAe:S ICLonab 1.922.074,3 1.977.518,3 2,9 22,49 24,84 26,27 10,40 16,8 43.235,0 49.126,1 51.943,9 13,6 20,1")
    achados, _ = ce.extrair_do_texto([texto])
    assert achados[("total", "BRASIL")]["anterior"] == 43235.0


def test_so_a_primeira_ocorrencia_de_cada_linha_vale():
    texto = TOTAL + "\nBRASIL 1,0 1,0 1,0 1,0 1,0 1,0 1,0 1,0 1,0"
    achados, _ = ce.extrair_do_texto([texto])
    assert achados[("total", "BRASIL")]["atual"] == 58043.6


def test_linha_do_rascunho_mapeia_colunas_e_deixa_vazio_o_que_falta():
    achados, _ = ce.extrair_do_texto([TOTAL, ARABICA])
    linha = ce.linha_do_rascunho(achados)
    assert linha["prod_total"] == 58043.6 and linha["prod_total_anterior"] == 44970.0
    assert linha["prod_ba_total"] == 4509.0 and linha["prod_ba_total_anterior"] == 3358.0
    assert linha["prod_arabica"] == 41744.8 and linha["prod_ba_arabica"] == 1737.0
    assert linha["prod_conilon"] is None and linha["prod_conilon_anterior"] is None
    assert linha["pagina"] == "total-BRASIL:1;arabica-BRASIL:2;total-BA:1;arabica-BA:2"


# ------------------------------------------------------------------ conferência automática

def _tabela(linhas):
    colunas = ["safra", "levantamento", "prod_total", "prod_total_anterior", "prod_arabica", "prod_arabica_anterior",
               "prod_conilon", "prod_conilon_anterior"]
    return pd.DataFrame(linhas, columns=colunas)


def _resultado(conf, safra, lev, regra):
    f = conf[(conf["safra"] == safra) & (conf["levantamento"] == lev) & (conf["regra"] == regra)]
    assert len(f) == 1
    return f["resultado"].iloc[0]


def test_conferencia_tudo_ok_e_sem_referencia_na_primeira_safra():
    t = _tabela([
        [2015, 4, 100.0, 90.0, 70.0, 60.0, 30.0, 30.0],
        [2016, 1, 110.0, 100.0, 80.0, 70.0, 30.0, 30.0],
    ])
    c = ce.conferencia_automatica(t)
    assert _resultado(c, 2015, 4, "anterior_prod_total") == "sem_referencia"
    assert _resultado(c, 2016, 1, "anterior_prod_total") == "ok"
    assert _resultado(c, 2016, 1, "anterior_prod_arabica") == "ok"
    assert _resultado(c, 2016, 1, "obrigatorias") == "ok"
    assert _resultado(c, 2016, 1, "soma_atual") == "ok"


def test_conferencia_reprova_soma_anterior_e_obrigatoria_vazia():
    t = _tabela([
        [2015, 4, 100.0, 90.0, 70.0, 60.0, 30.0, 30.0],
        [2016, 1, 110.0, 95.0, 80.0, None, 25.0, 30.0],
    ])
    c = ce.conferencia_automatica(t)
    assert _resultado(c, 2016, 1, "anterior_prod_total") == "revisao"     # 95 contra 100: só registra a revisão
    assert _resultado(c, 2016, 1, "soma_atual") == "falha"                # 80 + 25 contra 110
    assert _resultado(c, 2016, 1, "obrigatorias") == "falha"
    assert _resultado(c, 2016, 1, "anterior_prod_arabica") == "sem_referencia"


def test_conferencia_usa_o_ultimo_levantamento_da_safra_anterior():
    t = _tabela([
        [2015, 1, 50.0, None, 30.0, None, None, None],
        [2015, 4, 100.0, 90.0, 70.0, 60.0, None, None],
        [2016, 1, 110.0, 100.0, 80.0, 70.0, None, None],
    ])
    c = ce.conferencia_automatica(t)
    assert _resultado(c, 2016, 1, "anterior_prod_total") == "ok"
    assert _resultado(c, 2016, 1, "soma_atual") == "sem_referencia"       # sem conilon: não reprova


def test_conferencia_tolerancia_de_1_mil_sacas():
    t = _tabela([
        [2015, 4, 100.0, 90.0, 70.0, 60.0, 30.0, 30.0],
        [2016, 1, 110.0, 100.9, 80.0, 70.0, 29.1, 30.0],
    ])
    c = ce.conferencia_automatica(t)
    assert _resultado(c, 2016, 1, "anterior_prod_total") == "ok"
    assert _resultado(c, 2016, 1, "soma_atual") == "ok"                   # 80 + 29,1 - 110 = -0,9


XLS_2021_3 = Path(__file__).resolve().parents[1] / "dados" / "brutos" / "conab" / "xls" / "conab_safra2021_lev3.xls"


@pytest.mark.skipif(not XLS_2021_3.exists(), reason="xls da Conab não está no snapshot local")
def test_xls_le_faixa_como_ponto_medio():
    achados, problemas = ce.extrair_do_xls(XLS_2021_3)
    br = achados[("total", "BRASIL")]
    assert br["anterior"] == pytest.approx(63077.91241905756)
    assert br["atual"] == pytest.approx((46878.7 + 49588.62) / 2)
    assert br["pagina"] == "1 Café Total"
    assert ("arabica", "BA") in achados and ("conilon", "BRASIL") in achados
    assert problemas == []


def test_leituras_de_texto_so_aceitam_numero_impresso_na_pagina():
    paginas = [""] * 29
    paginas[9] = "Arabica 33.364,8 mil sacas; Conilon 15.442,2 mil sacas"
    paginas[25] = "x"
    achados, problemas = ce.aplicar_leituras_de_texto((2021, 2), {}, ["linha BRASIL da tabela arabica nao encontrada"], paginas)
    assert achados[("arabica", "BRASIL")]["atual"] == 33364.8
    assert achados[("conilon", "BRASIL")]["anterior"] is None
    assert achados[("arabica", "BRASIL")]["pagina"] == "p10"
    assert problemas == []
    achados, problemas = ce.aplicar_leituras_de_texto((2022, 2), {}, [], [""] * 29)
    assert achados == {} and len(problemas) == 2


def test_anterior_de_arabica_vazio_so_e_aceito_nas_leituras_de_texto():
    cols = ["safra", "levantamento", "prod_total", "prod_total_anterior", "prod_arabica", "prod_arabica_anterior",
            "prod_conilon", "prod_conilon_anterior"]
    t = pd.DataFrame([[2021, 2, 48807.0, 63000.0, 33364.8, None, 15442.2, None],
                      [2021, 1, 48807.0, 63000.0, 33364.8, None, 15442.2, None]], columns=cols)
    c = ce.conferencia_automatica(t)
    assert _resultado(c, 2021, 2, "obrigatorias") == "ok"
    assert _resultado(c, 2021, 1, "obrigatorias") == "falha"
    assert _resultado(c, 2021, 2, "soma_atual") == "ok"

def test_soma_anterior_aceita_so_nas_duas_linhas_do_autor():
    cols = ["safra", "levantamento", "prod_total", "prod_total_anterior", "prod_arabica", "prod_arabica_anterior",
            "prod_conilon", "prod_conilon_anterior"]
    t = pd.DataFrame([[2021, 3, 100.0, 63077.9, 60.0, 48737.2, 40.0, 14310.8],
                      [2021, 5, 100.0, 63077.9, 60.0, 48737.2, 40.0, 14310.8]], columns=cols)
    c = ce.conferencia_automatica(t)
    assert _resultado(c, 2021, 3, "soma_anterior") == "aceita"
    assert _resultado(c, 2021, 5, "soma_anterior") == "falha"