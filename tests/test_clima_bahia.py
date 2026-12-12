"""Clima da Bahia (Fase D, US4): funções puras do `clima_bahia.py`.

Parte 1: igualdade com o script 06 (decisão D2), média de DOM_BASILIO e PIATA e ausência de vazamento.
Parte 2: janela e z do A5, atraso do A4 (adendos 3.6 e 3.7), com séries sintéticas.
Parte 3: leitor e agregação do INMET, com trechos reais pequenos em tests/amostras/.
Os testes só leem os arquivos reais de dados/ (nunca gravam).
"""
import pathlib

import numpy as np
import pandas as pd
import pytest

import clima_bahia
import config

TOLERANCIA = 1e-12
DOM, PIATA = config.PONTOS_ALERTA_CHUVA


def mes(texto):
    return pd.Timestamp(texto + "-01")


def serie_mensal(valores, inicio="2015-01"):
    return pd.Series(valores, index=pd.date_range(inicio + "-01", periods=len(valores), freq="MS"), dtype=float)


def tabela_long(**series):
    """Tabela no formato de clima_pontos_bahia.csv, a partir de uma série por ponto."""
    partes = []
    for ponto, serie in series.items():
        partes.append(pd.DataFrame({"ponto": ponto, "mes": serie.index, "chuva_mm_dia": serie.values}))
    return pd.concat(partes, ignore_index=True)


def diferenca_maxima(esperado, obtido):
    comum = esperado.index.intersection(obtido.index)
    a, b = esperado.loc[comum], obtido.loc[comum]
    assert (a.isna() == b.isna()).all(), "ausências em lugares diferentes"
    valido = a.notna()
    assert valido.sum() > 0
    return float((a[valido] - b[valido]).abs().max())


# ---------------------------------------------------------------- parte 1: igualdade com o script 06 (D2)

@pytest.fixture(scope="module")
def pontos_originais(exigir):
    pontos = pd.read_csv(exigir("clima_pontos.csv"), parse_dates=["mes"])
    assert pontos["ponto"].nunique() == 4
    return pontos


@pytest.fixture(scope="module")
def dataset_original(exigir):
    return pd.read_csv(exigir("dataset_mensal.csv"), parse_dates=["mes"]).set_index("mes")


def test_os_4_pontos_originais_nao_tem_mes_com_falta_parcial(pontos_originais):
    ausentes = pontos_originais.groupby("mes")[["chuva_mm_dia", "temp_min_c"]].apply(lambda g: g.isna().sum())
    parcial = ausentes[(ausentes > 0).any(axis=1)]
    assert parcial.empty, f"meses com falta parcial: {list(parcial.index)}"


@pytest.mark.parametrize("coluna, base, lags", [
    ("chuva_mm_dia", "chuva_anom", (3, 6)),
    ("temp_min_c", "tempmin_anom", (3, 6)),
])
def test_funcao_nova_reproduz_o_script_06_a_1e_12(pontos_originais, dataset_original, coluna, base, lags):
    nomes = tuple(pontos_originais["ponto"].unique())
    media = clima_bahia.media_pontos(pontos_originais, nomes, coluna=coluna)
    anomalia = clima_bahia.anomalia_mensal(media, config.ANO_FIM_TREINO)
    assert diferenca_maxima(dataset_original[base], anomalia) < TOLERANCIA
    for lag in lags:
        defasada = clima_bahia.defasar(anomalia, lag)
        assert diferenca_maxima(dataset_original[f"{base}_l{lag}"], defasada) < TOLERANCIA, f"{base}_l{lag}"


def test_media_dos_4_pontos_bate_com_clima_regioes(exigir, pontos_originais):
    regioes = pd.read_csv(exigir("clima_regioes.csv"), parse_dates=["mes"]).set_index("mes")
    nomes = tuple(pontos_originais["ponto"].unique())
    media = clima_bahia.media_pontos(pontos_originais, nomes, coluna="chuva_mm_dia")
    assert diferenca_maxima(regioes["chuva_mm_dia"], media) < TOLERANCIA


def test_media_pontos_com_os_dois_presentes_e_a_media_simples():
    t = tabela_long(DOM_BASILIO=serie_mensal([1.0, 2.0, 3.0]), PIATA=serie_mensal([3.0, 4.0, 5.0]))
    media = clima_bahia.media_pontos(t, (DOM, PIATA))
    assert media.tolist() == [2.0, 3.0, 4.0]


def test_media_pontos_com_um_ausente_fica_ausente_nunca_o_valor_do_outro():
    t = tabela_long(DOM_BASILIO=serie_mensal([1.0, np.nan, 3.0]), PIATA=serie_mensal([3.0, 4.0, np.nan]))
    media = clima_bahia.media_pontos(t, (DOM, PIATA))
    assert media.iloc[0] == 2.0
    assert np.isnan(media.iloc[1]) and np.isnan(media.iloc[2])


def test_media_pontos_com_mes_sem_linha_de_um_ponto_fica_ausente():
    t = tabela_long(DOM_BASILIO=serie_mensal([1.0, 2.0, 3.0]), PIATA=serie_mensal([3.0, 4.0]))
    media = clima_bahia.media_pontos(t, (DOM, PIATA))
    assert np.isnan(media.loc[mes("2015-03")])


def test_media_pontos_ignora_pontos_fora_da_lista():
    t = tabela_long(DOM_BASILIO=serie_mensal([1.0]), PIATA=serie_mensal([3.0]), BRUMADO=serie_mensal([100.0]))
    assert clima_bahia.media_pontos(t, (DOM, PIATA)).tolist() == [2.0]


def resposta_power(chuva=None, tmin=None, tmax=None):
    parametros = {"PRECTOTCORR": chuva or {}, "T2M_MIN": tmin or {}, "T2M_MAX": tmax or {}}
    return {"properties": {"parameter": parametros}}


def test_power_menos_999_vira_ausente_e_chave_13_e_ignorada():
    resposta = resposta_power(
        chuva={"202301": 2.0, "202302": -999, "202313": 1.5},
        tmin={"202301": 15.0, "202302": 14.0, "202313": 14.5},
        tmax={"202301": 30.0, "202302": 31.0, "202313": 30.5})
    t = clima_bahia.power_json_para_tabela(resposta, "DOM_BASILIO")
    assert list(t.columns) == ["ponto", "mes", "chuva_mm_dia", "temp_min_c", "temp_max_c"]
    assert t["mes"].tolist() == [mes("2023-01"), mes("2023-02")]
    assert t["chuva_mm_dia"].iloc[0] == 2.0 and np.isnan(t["chuva_mm_dia"].iloc[1])
    assert t["temp_max_c"].tolist() == [30.0, 31.0]
    assert (t["ponto"] == "DOM_BASILIO").all()


def test_power_mes_inteiro_sem_dado_nao_vira_linha():
    resposta = resposta_power(chuva={"202301": 2.0, "202302": -999}, tmin={"202301": 15.0, "202302": -999},
                              tmax={"202301": 30.0, "202302": -999})
    t = clima_bahia.power_json_para_tabela(resposta, "PIATA")
    assert t["mes"].tolist() == [mes("2023-01")]


def test_variavel_da_bahia_so_usa_dados_ate_o_mes():
    """Mesmo padrão de test_variavel_so_usa_dados_ate_o_mes: trocar o futuro não muda o passado."""
    rng = np.random.default_rng(7)
    dom = serie_mensal(rng.uniform(0.1, 5, 120))
    piata = serie_mensal(rng.uniform(0.1, 5, 120))
    t = tabela_long(DOM_BASILIO=dom, PIATA=piata)
    corte = mes("2022-12")

    def variavel(tabela, lag):
        media = clima_bahia.media_pontos(tabela, (DOM, PIATA))
        return clima_bahia.defasar(clima_bahia.anomalia_mensal(media, config.ANO_FIM_TREINO), lag)

    futuro = t.copy()
    futuro.loc[futuro["mes"] > corte, "chuva_mm_dia"] += 50      # o futuro (depois de 2022) muda
    for lag in (3, 6):
        antes, depois = variavel(t, lag), variavel(futuro, lag)
        # a climatologia usa 2015 a 2022; alterar só 2023 em diante não mexe nela
        ate = antes.index <= mes("2022-12")
        assert np.allclose(antes[ate].dropna(), depois[ate].dropna(), atol=TOLERANCIA)
        # e a variável de um mês depende só de meses anteriores ou iguais ao dele
        recorte = variavel(t[t["mes"] <= mes("2023-05")], lag)
        assert recorte.loc[mes("2023-05")] == pytest.approx(variavel(t, lag).loc[mes("2023-05")], abs=TOLERANCIA)


def test_anomalia_usa_a_climatologia_de_2015_a_2022_apenas():
    s = serie_mensal([float(i % 12) for i in range(12 * 9)])       # 2015 a 2023
    s.iloc[-12:] += 100                                              # 2023 muito diferente
    anomalia = clima_bahia.anomalia_mensal(s, 2022)
    assert anomalia.iloc[:12 * 8].abs().max() == pytest.approx(0, abs=TOLERANCIA)
    assert anomalia.iloc[-12:].tolist() == pytest.approx([100.0] * 12)


# ---------------------------------------------------------------- parte 2: janela do A5 e atraso do A4 (3.6 e 3.7)

def clima_8_anos(valor=1.0):
    """2015-01 a 2022-12 constante, mais 2023-2026 para ter o que avaliar."""
    return serie_mensal([valor] * (12 * 12))


def test_oito_janelas_quando_nao_cruza_o_ano_e_sete_quando_cruza():
    s = clima_8_anos(1.0)
    assert clima_bahia.janelas_climatologicas(s, mes("2026-06")) == 8
    assert clima_bahia.janelas_climatologicas(s, mes("2026-03")) == 8
    assert clima_bahia.janelas_climatologicas(s, mes("2026-02")) == 7      # nov, dez, jan: cruza a virada
    assert clima_bahia.janelas_climatologicas(s, mes("2026-01")) == 7


def test_z_usa_desvio_padrao_populacional_ddof_0():
    valores = [1.0] * (12 * 12)
    # junho (mês 6) de 2015 a 2022: a janela abr-mai-jun é a média de 3 meses; variamos só junho
    s = serie_mensal(valores)
    for ano, extra in zip(range(2015, 2023), [0, 1, 2, 3, 4, 5, 6, 7]):
        s.loc[mes(f"{ano}-06")] += 3 * extra          # média da janela = 1 + extra
    s.loc[mes("2026-06")] = 1 + 3 * 10                # janela atual: média 11
    z, media_clim, seca, meses = clima_bahia.z_chuva_3m(s.loc[:mes("2026-06")], mes("2026-06"))
    clim = np.array([1 + e for e in range(8)], dtype=float)
    assert media_clim == pytest.approx(clim.mean())
    assert z == pytest.approx((11 - clim.mean()) / clim.std(ddof=0))
    assert z != pytest.approx((11 - clim.mean()) / clim.std(ddof=1))
    assert seca is False


def test_janela_termina_no_ultimo_mes_com_dado_e_nao_no_mes_da_previsao():
    s = clima_8_anos(1.0).loc[:mes("2026-04")]
    z, media_clim, seca, meses = clima_bahia.z_chuva_3m(s, mes("2026-09"))
    assert meses == [mes("2026-02"), mes("2026-03"), mes("2026-04")]


def test_ultimo_mes_com_dado_ignora_meses_com_valor_ausente_no_fim():
    s = clima_8_anos(1.0)
    s.loc[mes("2026-05"):] = np.nan
    _, _, _, meses = clima_bahia.z_chuva_3m(s, mes("2026-09"))
    assert meses[-1] == mes("2026-04")


def test_janela_nao_usa_dado_depois_do_mes_da_previsao():
    s = clima_8_anos(1.0)
    _, _, _, meses = clima_bahia.z_chuva_3m(s, mes("2025-03"))
    assert meses == [mes("2025-01"), mes("2025-02"), mes("2025-03")]
    alterado = s.copy()
    alterado.loc[mes("2025-04"):] = 99.0
    assert clima_bahia.z_chuva_3m(alterado, mes("2025-03"))[:3] == clima_bahia.z_chuva_3m(s, mes("2025-03"))[:3]


def test_mes_faltando_na_janela_devolve_none_sem_preencher():
    s = clima_8_anos(1.0).loc[:mes("2026-06")]
    s.loc[mes("2026-05")] = np.nan
    assert clima_bahia.z_chuva_3m(s, mes("2026-06")) is None


def test_ponto_sem_nenhum_dado_devolve_none():
    s = clima_8_anos(np.nan)
    assert clima_bahia.z_chuva_3m(s, mes("2026-06")) is None


def test_media_climatologica_exatamente_meio_mm_dia_nao_e_estacao_seca():
    s = clima_8_anos(0.5)
    s.loc[mes("2026-06")] = 0.1
    z, media_clim, seca, _ = clima_bahia.z_chuva_3m(s.loc[:mes("2026-06")], mes("2026-06"))
    assert media_clim == pytest.approx(0.5)
    assert seca is False


def test_media_climatologica_abaixo_de_meio_mm_dia_e_estacao_seca():
    s = clima_8_anos(0.49)
    _, media_clim, seca, _ = clima_bahia.z_chuva_3m(s.loc[:mes("2026-06")], mes("2026-06"))
    assert seca is True


def test_climatologia_so_usa_janelas_inteiras_dentro_de_2015_a_2022():
    s = clima_8_anos(1.0)
    s.loc[mes("2023-01"):] = 40.0                         # fora da climatologia: não pode entrar
    _, media_clim, _, _ = clima_bahia.z_chuva_3m(s.loc[:mes("2026-06")], mes("2026-06"))
    assert media_clim == pytest.approx(1.0)


def test_janela_climatologica_incompleta_nao_entra():
    s = clima_8_anos(1.0)
    s.loc[mes("2018-05")] = np.nan                          # estraga a janela de 2018 (abr-mai-jun)
    assert clima_bahia.janelas_climatologicas(s, mes("2026-06")) == 7


def test_serie_constante_na_climatologia_nao_da_z_mas_da_janela_seca():
    s = clima_8_anos(0.0)
    z, media_clim, seca, _ = clima_bahia.z_chuva_3m(s.loc[:mes("2026-06")], mes("2026-06"))
    assert z is None and seca is True


def test_z_e_calculado_por_ponto_com_series_independentes():
    rng = np.random.default_rng(3)
    a = serie_mensal(rng.uniform(1, 5, 144))
    b = serie_mensal(rng.uniform(1, 5, 144))
    za = clima_bahia.z_chuva_3m(a, mes("2026-09"))
    zb = clima_bahia.z_chuva_3m(b, mes("2026-09"))
    assert za[0] != zb[0]


def test_meses_da_janela_atravessam_a_virada_do_ano():
    s = clima_8_anos(1.0).loc[:mes("2026-01")]
    _, _, _, meses = clima_bahia.z_chuva_3m(s, mes("2026-01"))
    assert meses == [mes("2025-11"), mes("2025-12"), mes("2026-01")]


def test_atraso_usa_o_ponto_mais_atrasado():
    t = tabela_long(DOM_BASILIO=serie_mensal([1.0] * 138),          # 2015-01 a 2026-06
                    PIATA=serie_mensal([1.0] * 136))                # 2015-01 a 2026-04
    assert clima_bahia.atraso_clima_bahia(t, mes("2026-09"), (DOM, PIATA)) == 5


def test_atraso_conta_meses_de_calendario_na_virada_do_ano():
    t = tabela_long(DOM_BASILIO=serie_mensal([1.0] * 131), PIATA=serie_mensal([1.0] * 131))   # até 2025-11
    assert clima_bahia.atraso_clima_bahia(t, mes("2026-02"), (DOM, PIATA)) == 3


def test_atraso_ignora_meses_com_valor_ausente_e_dado_futuro():
    d = serie_mensal([1.0] * 138)
    d.loc[mes("2026-05"):] = np.nan
    p = serie_mensal([1.0] * 138)
    t = tabela_long(DOM_BASILIO=d, PIATA=p)
    assert clima_bahia.atraso_clima_bahia(t, mes("2026-09"), (DOM, PIATA)) == 5          # DOM: 2026-04
    assert clima_bahia.atraso_clima_bahia(t, mes("2026-03"), (DOM, PIATA)) == 0          # só conta dado até o mês da previsão


def test_atraso_none_se_algum_ponto_nao_tem_dado():
    t = tabela_long(DOM_BASILIO=serie_mensal([1.0] * 12), PIATA=serie_mensal([np.nan] * 12))
    assert clima_bahia.atraso_clima_bahia(t, mes("2026-09"), (DOM, PIATA)) is None
    sem_ponto = tabela_long(DOM_BASILIO=serie_mensal([1.0] * 12))
    assert clima_bahia.atraso_clima_bahia(sem_ponto, mes("2026-09"), (DOM, PIATA)) is None


def test_atraso_zero_quando_o_dado_chega_ao_mes_da_previsao():
    t = tabela_long(DOM_BASILIO=serie_mensal([1.0] * 12), PIATA=serie_mensal([1.0] * 12))
    assert clima_bahia.atraso_clima_bahia(t, mes("2015-12"), (DOM, PIATA)) == 0



# ---------------------------------------------------------------- parte 3: INMET (leitor, agregação, validação, --offline)

AMOSTRAS = pathlib.Path(__file__).parent / "amostras"
CABECALHO_2016 = ("REGIÃO:;NE\nUF:;BA\nESTAÇÃO:;BRUMADO\nCODIGO (WMO):;A433\nLATITUDE:;-14,18\nLONGITUDE:;-41,67\n"
                  "ALTITUDE:;473\nDATA DE FUNDAÇÃO (YYYY-MM-DD):;2008-04-27\n")


def csv_inmet(linhas, cabecalho="DATA (YYYY-MM-DD);HORA (UTC);PRECIPITAÇÃO TOTAL, HORÁRIO (mm);"
                                "TEMPERATURA MÁXIMA NA HORA ANT. (AUT) (°C);TEMPERATURA MÍNIMA NA HORA ANT. (AUT) (°C);"):
    return (CABECALHO_2016 + cabecalho + "\n" + "\n".join(linhas) + "\n").encode("latin-1")


def horario_sintetico(inicio_utc, horas, chuva=1.0, tmax=30.0, tmin=20.0):
    datas = pd.date_range(inicio_utc, periods=horas, freq="h")
    return pd.DataFrame({"datahora_utc": datas, "chuva_mm": float(chuva), "temp_max_c": float(tmax),
                         "temp_min_c": float(tmin)})


@pytest.mark.parametrize("ano, estacao", [(2015, "A433"), (2016, "A433"), (2019, "A430"), (2022, "A433")])
def test_leitor_le_as_amostras_reais_de_anos_diferentes(ano, estacao):
    bruto = (AMOSTRAS / f"inmet_{ano}_{estacao}.csv").read_bytes()
    h = clima_bahia.ler_inmet_csv(bruto)
    linhas = [l for l in bruto.decode("latin-1").splitlines()[9:] if l.strip()]
    assert len(h) == len(linhas)
    assert list(h.columns) == ["datahora_utc", "chuva_mm", "temp_max_c", "temp_min_c"]
    assert h["datahora_utc"].iloc[0] == pd.Timestamp(f"{ano}-01-01 00:00")
    assert h["datahora_utc"].iloc[23] == pd.Timestamp(f"{ano}-01-01 23:00")
    assert h["datahora_utc"].is_monotonic_increasing
    # as horas sem registro (-9999 ou campo vazio, conforme o ano) viram ausentes; nada mais
    sem_registro = sum(1 for l in linhas if l.split(";")[2].strip() in ("", "-9999"))
    assert sem_registro > 0
    assert int(h["chuva_mm"].isna().sum()) == sem_registro
    assert (h["chuva_mm"].dropna() >= 0).all()
    assert h["temp_max_c"].dropna().between(0, 50).all() and h["temp_min_c"].dropna().between(0, 50).all()


def test_amostras_cobrem_pelo_menos_tres_anos_e_os_dois_formatos_de_data():
    textos = {a.name: a.read_bytes().decode("latin-1") for a in AMOSTRAS.glob("inmet_*.csv")}
    assert len(textos) >= 3
    assert any("\n2015-01-01;00:00;" in t or "\n2016-01-01;00:00;" in t for t in textos.values())
    assert any("\n2019/01/01;0000 UTC;" in t for t in textos.values())


def test_leitor_os_dois_formatos_de_data_e_hora_dao_o_mesmo_instante():
    a = clima_bahia.ler_inmet_csv(csv_inmet(["2016-03-05;14:00;1,5;30,1;20,2;"]))
    b = clima_bahia.ler_inmet_csv(csv_inmet(["2016/03/05;1400 UTC;1,5;30,1;20,2;"],
                                            cabecalho="Data;Hora UTC;PRECIPITAÇÃO TOTAL, HORÁRIO (mm);"
                                                      "TEMPERATURA MÁXIMA NA HORA ANT. (AUT) (°C);"
                                                      "TEMPERATURA MÍNIMA NA HORA ANT. (AUT) (°C);"))
    assert a.equals(b)
    assert a["datahora_utc"].iloc[0] == pd.Timestamp("2016-03-05 14:00")
    assert a["chuva_mm"].iloc[0] == 1.5                      # vírgula decimal


def test_leitor_menos_9999_e_campo_vazio_viram_ausente_e_virgula_inicial_e_decimal():
    h = clima_bahia.ler_inmet_csv(csv_inmet(["2016-03-05;00:00;-9999;-9999;-9999;",
                                             "2016-03-05;01:00;;;;",
                                             "2016-03-05;02:00;,1;30;20;"]))
    assert h["chuva_mm"].isna().tolist() == [True, True, False]
    assert h["chuva_mm"].iloc[2] == pytest.approx(0.1)
    assert h["temp_max_c"].isna().tolist() == [True, True, False]


def test_leitor_acha_colunas_por_nome_com_ordem_diferente_e_coluna_vazia_extra():
    cab = ("DATA (YYYY-MM-DD);HORA (UTC);TEMPERATURA MÍNIMA NA HORA ANT. (AUT) (°C);"
           "PRECIPITAÇÃO TOTAL, HORÁRIO (mm);TEMPERATURA MÁXIMA NA HORA ANT. (AUT) (°C);;")
    h = clima_bahia.ler_inmet_csv(csv_inmet(["2016-03-05;00:00;19;2,5;31;;"], cabecalho=cab))
    assert h.iloc[0]["chuva_mm"] == 2.5 and h.iloc[0]["temp_min_c"] == 19 and h.iloc[0]["temp_max_c"] == 31


def test_leitor_falha_com_mensagem_clara_sem_a_coluna_de_chuva():
    with pytest.raises(ValueError, match="precipitação"):
        clima_bahia.ler_inmet_csv(csv_inmet(["2016-03-05;00:00;30;20;"],
                                            cabecalho="DATA (YYYY-MM-DD);HORA (UTC);TEMPERATURA MÁXIMA NA HORA ANT. (AUT) (°C);"
                                                      "TEMPERATURA MÍNIMA NA HORA ANT. (AUT) (°C);"))


def test_leitor_falha_com_mensagem_clara_sem_cabecalho_ou_com_data_desconhecida():
    with pytest.raises(ValueError, match="cabeçalho"):
        clima_bahia.ler_inmet_csv(b"nada;a;ver\n1;2;3\n")
    with pytest.raises(ValueError, match="data"):
        clima_bahia.ler_inmet_csv(csv_inmet(["05.03.2016;00:00;1;30;20;"]))


def test_virada_do_dia_utc_para_utc_menos_3():
    """As 3 primeiras horas UTC de abril são o fim de março no horário local; a hora UTC 02:00 de março é fevereiro."""
    horario = horario_sintetico("2023-03-01 02:00", 1 + 744)     # 1 h de fevereiro local + março local inteiro
    mensal = clima_bahia.agregar_inmet(horario, inicio=pd.Timestamp("2023-02-01"), fim=pd.Timestamp("2023-04-01"))
    por_mes = mensal.set_index("mes")
    assert por_mes.loc["2023-03-01", "pct_horas_chuva"] == pytest.approx(1.0)
    assert por_mes.loc["2023-02-01", "pct_horas_chuva"] == pytest.approx(1 / (24 * 28))
    assert por_mes.loc["2023-04-01", "pct_horas_chuva"] == 0
    assert por_mes.loc["2023-03-01", "chuva_total_mm"] == pytest.approx(744.0)


def test_limite_de_80_por_cento_das_horas_79_e_invalido_e_80_e_valido():
    # abril de 2023: 720 horas; 80% = 576
    def mes_com(horas_validas):
        h = horario_sintetico("2023-04-01 03:00", 720)
        h.loc[h.index[horas_validas:], "chuva_mm"] = np.nan
        return clima_bahia.agregar_inmet(h, inicio=pd.Timestamp("2023-04-01"), fim=pd.Timestamp("2023-04-01")).iloc[0]

    valido = mes_com(576)
    assert bool(valido["mes_valido"]) and valido["pct_horas_chuva"] == pytest.approx(0.8)
    assert valido["chuva_total_mm"] == pytest.approx(576.0)
    invalido = mes_com(575)                                        # 79,86%
    assert not bool(invalido["mes_valido"])
    assert np.isnan(invalido["chuva_mm_dia"]) and np.isnan(invalido["chuva_total_mm"]) and np.isnan(invalido["temp_min_c"])
    assert mes_com(0)["pct_horas_chuva"] == 0


def test_agregacao_mensal_mm_por_dia_e_media_das_temperaturas_diarias():
    h = horario_sintetico("2023-04-01 03:00", 720, chuva=0.5)
    h["temp_max_c"] = [30.0 if i % 24 == 5 else 25.0 for i in range(720)]      # máxima diária 30
    h["temp_min_c"] = [18.0 if i % 24 == 9 else 22.0 for i in range(720)]      # mínima diária 18
    linha = clima_bahia.agregar_inmet(h, inicio=pd.Timestamp("2023-04-01"), fim=pd.Timestamp("2023-04-01")).iloc[0]
    assert linha["chuva_total_mm"] == pytest.approx(360.0)
    assert linha["chuva_mm_dia"] == pytest.approx(360.0 / 30)
    assert linha["temp_max_c"] == pytest.approx(30.0) and linha["temp_min_c"] == pytest.approx(18.0)


def test_agregacao_completa_a_grade_com_mes_sem_nenhuma_hora_invalido():
    h = horario_sintetico("2023-03-01 03:00", 744)
    mensal = clima_bahia.agregar_inmet(h, inicio=pd.Timestamp("2023-01-01"), fim=pd.Timestamp("2023-05-01"))
    assert mensal["mes"].tolist() == list(pd.date_range("2023-01-01", "2023-05-01", freq="MS"))
    assert mensal["mes_valido"].tolist() == [False, False, True, False, False]


def test_agregacao_sem_nenhuma_hora_devolve_grade_toda_invalida():
    vazio = pd.DataFrame(columns=["datahora_utc", "chuva_mm", "temp_max_c", "temp_min_c"])
    mensal = clima_bahia.agregar_inmet(vazio, inicio=pd.Timestamp("2023-01-01"), fim=pd.Timestamp("2023-03-01"))
    assert len(mensal) == 3 and not mensal["mes_valido"].any()


def test_horas_duplicadas_nao_contam_duas_vezes():
    h = horario_sintetico("2023-04-01 03:00", 720)
    dupla = pd.concat([h, h.iloc[:100]], ignore_index=True)
    linha = clima_bahia.agregar_inmet(dupla, inicio=pd.Timestamp("2023-04-01"), fim=pd.Timestamp("2023-04-01")).iloc[0]
    assert linha["chuva_total_mm"] == pytest.approx(720.0)


def test_validacao_power_inmet_correlacao_vies_e_so_meses_validos_nas_duas_fontes():
    meses = pd.date_range("2015-01-01", periods=36, freq="MS")
    rng = np.random.default_rng(11)
    inmet_chuva = rng.uniform(0.2, 5, 36)
    power = pd.DataFrame({"ponto": "BRUMADO", "mes": meses, "chuva_mm_dia": inmet_chuva + 0.5})
    inmet = pd.DataFrame({"estacao": "A433", "mes": meses, "chuva_mm_dia": inmet_chuva, "mes_valido": True})
    inmet.loc[:5, "mes_valido"] = False                        # 6 meses inválidos não contam
    v = clima_bahia.validar_power_inmet(power, inmet).set_index("estacao")
    assert v.loc["A433", "meses_em_comum"] == 30
    assert v.loc["A433", "corr_chuva"] == pytest.approx(1.0)
    assert v.loc["A433", "corr_anomalia"] == pytest.approx(1.0)
    assert v.loc["A433", "vies_mm_dia"] == pytest.approx(0.5)
    assert "A425" not in v.index                               # sem ponto correspondente no NASA POWER


# --offline: nunca usa a rede (adendo 3.7e)

@pytest.fixture()
def script18(tmp_path, monkeypatch):
    import importlib
    import zipfile
    modulo = importlib.import_module("18_clima_bahia")
    pasta_inmet, cache = tmp_path / "inmet", tmp_path / "cache"
    cache.mkdir()
    monkeypatch.setattr(config, "PASTA_INMET", pasta_inmet)
    monkeypatch.setattr(config, "PASTA_CACHE_INMET", cache)
    monkeypatch.setattr(modulo, "MANIFESTO", pasta_inmet / "inmet_arquivos.csv")
    conteudo = (AMOSTRAS / "inmet_2016_A433.csv").read_bytes()
    for ano in range(config.INMET_ANO_INICIO, config.INMET_ANO_FIM + 1):
        nome = f"INMET_NE_BA_A433_BRUMADO_01-01-{ano}_A_31-12-{ano}.CSV"
        with zipfile.ZipFile(cache / f"{ano}.zip", "w") as z:
            z.writestr(f"{ano}/{nome}", conteudo)

    def sem_rede(*args, **kwargs):
        raise AssertionError("o --offline não pode usar a rede")

    monkeypatch.setattr(modulo.requests, "get", sem_rede)
    return modulo


def test_offline_extrai_do_zip_do_cache_so_o_que_falta_e_nunca_usa_a_rede(script18):
    arquivos = script18.obter_inmet(offline=True)
    assert len(arquivos["A433"]) == config.INMET_ANO_FIM - config.INMET_ANO_INICIO + 1
    assert arquivos["A430"] == [] and arquivos["A425"] == []
    assert all(c.exists() for c in arquivos["A433"])
    manifesto = script18.ler_manifesto()
    assert set(manifesto["zip_sha256"]) and (manifesto["ano"].nunique() == len(arquivos["A433"]))


def test_offline_com_snapshot_funciona_sem_o_cache_de_zips(script18):
    script18.obter_inmet(offline=True)                         # primeira vez: extrai do cache
    for zip_cache in config.PASTA_CACHE_INMET.glob("*.zip"):
        zip_cache.unlink()                                     # snapshot sem o cache (SC-D09)
    arquivos = script18.obter_inmet(offline=True)
    assert len(arquivos["A433"]) == config.INMET_ANO_FIM - config.INMET_ANO_INICIO + 1


def test_offline_prefere_o_csv_de_dados_brutos_inmet_ao_zip(script18):
    script18.obter_inmet(offline=True)
    alvo = sorted(config.PASTA_INMET.glob("INMET_*.CSV"))[0]
    marcado = alvo.read_bytes() + b"; marca\n"
    alvo.write_bytes(marcado)
    script18.obter_inmet(offline=True)
    assert alvo.read_bytes() == marcado                        # não foi sobrescrito pelo ZIP do cache


def test_offline_sem_csv_e_sem_zip_para_com_mensagem_clara(script18):
    for zip_cache in config.PASTA_CACHE_INMET.glob("*.zip"):
        zip_cache.unlink()
    with pytest.raises(SystemExit) as saida:
        script18.obter_inmet(offline=True)
    assert saida.value.code == 1


def test_script_18_so_grava_nomes_novos(script18):
    for nome in ("dataset_mensal.csv", "clima_pontos.csv", "validacao_cruzada.csv"):
        with pytest.raises(SystemExit):
            script18.verificar_gravacao(config.DADOS_BRUTOS / nome)


# ---- dado real da US5 (T061, só leitura): chuva da Bahia no dataset da Fase D ----

def test_chuva_anom_ba_sem_dado_posterior_e_ausente_quando_falta_um_ponto():
    import config as _config
    pontos = pd.read_csv(_config.DADOS_BRUTOS / "clima_pontos_bahia.csv", parse_dates=["mes"])
    dataset = pd.read_csv(_config.ARQ_DATASET_FASE_D, parse_dates=["mes"])
    media = clima_bahia.media_pontos(pontos, _config.PONTOS_ALERTA_CHUVA)
    anomalia = clima_bahia.anomalia_mensal(media, _config.ANO_CLIMATOLOGIA_FIM)
    for lag in (3, 6):
        esperado = dataset["mes"].map(anomalia.shift(lag))
        coluna = dataset[f"chuva_anom_ba_l{lag}"]
        assert (coluna.isna() == esperado.isna()).all()
        assert np.allclose(coluna.dropna(), esperado.dropna(), atol=1e-12)
        fonte = dataset["mes"] - pd.DateOffset(months=lag)
        assert (fonte <= dataset["mes"]).all()
    faltando = media[media.isna()].index
    assert all(pd.isna(dataset.loc[dataset["mes"] == m + pd.DateOffset(months=3), "chuva_anom_ba_l3"]).all() for m in faltando)