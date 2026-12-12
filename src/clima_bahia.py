"""Clima da Bahia (Fase D): funções puras, sem leitura de arquivo dentro da lógica.

NASA POWER: `power_json_para_tabela`. Variáveis de H8: `media_pontos`, `anomalia_mensal`, `defasar` (mesma conta e
mesma ordem de operações do script 06, decisão D2). Alertas A4 e A5 (pré-registro 3.4 e adendos 3.6 e 3.7):
`z_chuva_3m` e `atraso_clima_bahia`, que só leem o NASA POWER. INMET: leitor, agregação e validação (só validação e contexto).
"""
import io
import re
import unicodedata

import numpy as np
import pandas as pd

import alertas
import config

COLUNAS_POWER = {"PRECTOTCORR": "chuva_mm_dia", "T2M_MIN": "temp_min_c", "T2M_MAX": "temp_max_c"}


def power_json_para_tabela(json_resposta, ponto):
    """Resposta JSON do NASA POWER (mensal) -> `ponto, mes, chuva_mm_dia, temp_min_c, temp_max_c`.

    Mesmo tratamento do script 03: ignora a chave que termina em 13 (média anual) e troca -999 por ausente.
    """
    dados = json_resposta["properties"]["parameter"]
    linhas = []
    for variavel, serie in dados.items():
        for chave, valor in serie.items():
            if chave.endswith("13"):
                continue
            linhas.append({"ponto": ponto, "mes": pd.to_datetime(chave, format="%Y%m"),
                           "variavel": variavel, "valor": valor})
    tabela = pd.DataFrame(linhas, columns=["ponto", "mes", "variavel", "valor"])
    tabela["valor"] = tabela["valor"].replace(-999, np.nan)
    largo = tabela.pivot_table(index=["ponto", "mes"], columns="variavel", values="valor").reset_index()
    largo = largo.rename(columns=COLUNAS_POWER)
    for coluna in COLUNAS_POWER.values():
        if coluna not in largo.columns:
            largo[coluna] = np.nan
    largo.columns.name = None
    return largo[["ponto", "mes", "chuva_mm_dia", "temp_min_c", "temp_max_c"]]


def media_pontos(tabela_pontos, pontos, coluna="chuva_mm_dia"):
    """Média simples por mês dos pontos; exige todos os pontos no mês (`skipna=False`, adendo 3.7d).

    Se um ponto faltar (sem linha ou com valor ausente), a média do mês fica ausente.
    """
    recorte = tabela_pontos[tabela_pontos["ponto"].isin(pontos)]
    largo = recorte.pivot_table(index="mes", columns="ponto", values=coluna, dropna=False)
    largo = largo.reindex(columns=list(pontos))
    media = largo.mean(axis=1, skipna=False)
    media.name = coluna
    return media.sort_index()


def anomalia_mensal(serie, ano_fim_climatologia):
    """Desvio do mês em relação à média do mesmo mês até `ano_fim_climatologia`; ordem de operações do script 06."""
    mes_do_ano = pd.Series(serie.index.month, index=serie.index)
    base = serie[serie.index.year <= ano_fim_climatologia]
    media_do_mes = base.groupby(base.index.month).mean()
    return serie - mes_do_ano.map(media_do_mes)


def defasar(serie, meses):
    return serie.shift(meses)


def _mes_a_mes(serie):
    """Série mensal contínua (um valor por mês de calendário; mês sem linha vira ausente)."""
    serie = serie.dropna()
    if serie.empty:
        return serie
    return serie.reindex(pd.date_range(serie.index.min(), serie.index.max(), freq="MS"))


def ultimo_mes_com_dado(serie, mes_previsao):
    """Último mês com dado, até o mês da previsão (nunca depois); None se não houver."""
    visivel = serie[serie.index <= pd.Timestamp(mes_previsao)].dropna()
    return None if visivel.empty else visivel.index.max()


def meses_da_janela(fim, n=config.JANELA_CHUVA_MESES):
    return list(pd.date_range(end=fim, periods=n, freq="MS"))


def _media_janela(serie, fim, n=config.JANELA_CHUVA_MESES):
    meses = meses_da_janela(fim, n)
    if not all(m in serie.index for m in meses):
        return None
    valores = serie.loc[meses]
    return None if valores.isna().any() else float(valores.mean())


def _medias_climatologicas(serie, mes_final):
    """Média da janela terminada no mês de calendário de `mes_final`, em cada ano da climatologia.

    Só janelas inteiras dentro de 2015-01 a 2022-12 e sem mês ausente (7 janelas quando cruza a virada do ano).
    """
    inicio = pd.Timestamp(year=config.ANO_CLIMATOLOGIA_INICIO, month=1, day=1)
    fim_climatologia = pd.Timestamp(year=config.ANO_CLIMATOLOGIA_FIM, month=12, day=1)
    medias = []
    for ano in range(config.ANO_CLIMATOLOGIA_INICIO, config.ANO_CLIMATOLOGIA_FIM + 1):
        fim = pd.Timestamp(year=ano, month=pd.Timestamp(mes_final).month, day=1)
        meses = meses_da_janela(fim)
        if meses[0] < inicio or meses[-1] > fim_climatologia:
            continue
        media = _media_janela(serie, fim)
        if media is not None:
            medias.append(media)
    return medias


def janelas_climatologicas(serie_mensal, mes_previsao):
    """Quantas janelas climatológicas valem para a janela que termina no último mês com dado."""
    fim = ultimo_mes_com_dado(serie_mensal, mes_previsao)
    return 0 if fim is None else len(_medias_climatologicas(serie_mensal, fim))


def z_chuva_3m(serie_mensal, mes_previsao):
    """z da chuva média dos 3 últimos meses de um ponto (adendos 3.6 e 3.7).

    A janela são 3 meses de calendário consecutivos que terminam no último mês com dado do ponto, até o mês da
    previsão. Se faltar algum, devolve None (o painel avisa; nada é preenchido). Climatologia: a mesma janela em
    cada ano de 2015 a 2022; desvio padrão populacional (ddof = 0). Devolve (z, média climatológica, estação
    seca, meses da janela); z é None se a climatologia não tem variação ou tem menos de 2 janelas.
    """
    fim = ultimo_mes_com_dado(serie_mensal, mes_previsao)
    if fim is None:
        return None
    serie = serie_mensal[serie_mensal.index <= pd.Timestamp(mes_previsao)]
    atual = _media_janela(serie, fim)
    if atual is None:
        return None
    climatologia = np.array(_medias_climatologicas(serie_mensal, fim), dtype=float)
    meses = meses_da_janela(fim)
    if len(climatologia) < 2:
        return None, None, None, meses
    media_clim = float(climatologia.mean())
    desvio = float(climatologia.std(ddof=0))
    z = (atual - media_clim) / desvio if desvio > 0 else None
    return z, media_clim, bool(alertas.e_janela_seca(media_clim)), meses


def atraso_clima_bahia(tabela_pontos, mes_previsao, pontos, coluna="chuva_mm_dia"):
    """Meses de calendário entre o mais antigo dos últimos meses com dado dos pontos e o mês da previsão (3.7b).

    None se algum ponto não tem dado nenhum até o mês da previsão.
    """
    mes_previsao = pd.Timestamp(mes_previsao)
    ultimos = []
    for ponto in pontos:
        serie = tabela_pontos[tabela_pontos["ponto"] == ponto].set_index("mes")[coluna]
        ultimo = ultimo_mes_com_dado(serie, mes_previsao)
        if ultimo is None:
            return None
        ultimos.append(ultimo)
    mais_antigo = min(ultimos)
    return (mes_previsao.year - mais_antigo.year) * 12 + mes_previsao.month - mais_antigo.month


# ---------------------------------------------------------------- INMET (só validação e contexto, adendo 3.7c)

def _normalizar(texto):
    sem_acento = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", sem_acento).strip().upper()


def _para_numero(coluna):
    """Texto com vírgula decimal -> número; -9999 (e qualquer valor menor que -9998) vira ausente."""
    numero = pd.to_numeric(coluna.astype(str).str.strip().str.replace(",", ".", regex=False), errors="coerce")
    return numero.where(numero > -9998)


def _datas(coluna):
    texto = coluna.astype(str).str.strip().str.replace("/", "-", regex=False)
    ano_primeiro = texto.str.match(r"^\d{4}-\d{2}-\d{2}$")
    if ano_primeiro.all():
        return pd.to_datetime(texto, format="%Y-%m-%d")
    if (~ano_primeiro).all() and texto.str.match(r"^\d{2}-\d{2}-\d{4}$").all():
        return pd.to_datetime(texto, format="%d-%m-%Y")
    raise ValueError("formato de data do INMET não reconhecido (esperado AAAA-MM-DD, AAAA/MM/DD ou DD/MM/AAAA)")


def _horas(coluna):
    digitos = coluna.astype(str).str.replace(r"\D", "", regex=True).str.zfill(4).str[:4]
    if not digitos.str.match(r"^([01]\d|2[0-3])[0-5]\d$").all():
        raise ValueError("formato de hora do INMET não reconhecido (esperado 0000, 00:00 ou 0000 UTC)")
    return pd.to_timedelta(digitos.str[:2].astype(int), unit="h") + pd.to_timedelta(digitos.str[2:].astype(int), unit="m")


def ler_inmet_csv(origem):
    """Lê o CSV horário de uma estação (bytes, texto ou arquivo aberto em modo binário).

    Acha as colunas pelo nome (sem posição fixa), tolera as linhas de metadados do topo, o `;` no fim da linha,
    colunas vazias, as duas formas de data e de hora, decimal com vírgula e -9999. Devolve
    `datahora_utc, chuva_mm, temp_max_c, temp_min_c` (horas sem registro ficam ausentes).
    """
    if hasattr(origem, "read"):
        origem = origem.read()
    texto = origem.decode("latin-1") if isinstance(origem, (bytes, bytearray)) else str(origem)
    linhas = texto.splitlines()
    topo = next((i for i, linha in enumerate(linhas[:40])
                 if _normalizar(linha.split(";")[0]).startswith("DATA") and "HORA" in _normalizar(linha)), None)
    if topo is None:
        raise ValueError("cabeçalho do INMET não encontrado (linha com DATA e HORA)")
    tabela = pd.read_csv(io.StringIO("\n".join(linhas[topo:])), sep=";", dtype=str, keep_default_na=False)
    tabela.columns = [_normalizar(c) for c in tabela.columns]
    tabela = tabela.loc[:, [c for c in tabela.columns if c and not c.startswith("UNNAMED")]]

    def achar(*pedacos, inicio=False):
        for coluna in tabela.columns:
            if all(p in coluna for p in pedacos) and (not inicio or coluna.startswith(pedacos[0])):
                return coluna
        return None

    c_data, c_hora = achar("DATA", inicio=True), achar("HORA", inicio=True)
    c_chuva = achar("PRECIPITACAO", "TOTAL")
    c_tmax = achar("TEMPERATURA", "MAXIMA", "HORA ANT")
    c_tmin = achar("TEMPERATURA", "MINIMA", "HORA ANT")
    if c_chuva is None:
        raise ValueError("coluna de precipitação não encontrada no CSV do INMET")
    if c_data is None or c_hora is None:
        raise ValueError("colunas de data e hora não encontradas no CSV do INMET")
    tabela = tabela[tabela[c_data].str.strip() != ""]
    saida = pd.DataFrame({
        "datahora_utc": _datas(tabela[c_data]) + _horas(tabela[c_hora]),
        "chuva_mm": _para_numero(tabela[c_chuva]),
        "temp_max_c": _para_numero(tabela[c_tmax]) if c_tmax else np.nan,
        "temp_min_c": _para_numero(tabela[c_tmin]) if c_tmin else np.nan,
    })
    return saida.reset_index(drop=True)


def agregar_inmet(horario, minimo_horas=config.MIN_HORAS_CHUVA, inicio=None, fim=None):
    """Horário -> diário -> mensal de uma estação, no dia local (UTC−3).

    Mês válido só com pelo menos `minimo_horas` das horas do mês com registro de chuva; senão tudo fica ausente.
    Chuva do mês = soma das horas; mm/dia = soma / dias do mês. Máxima e mínima do mês = média das máximas e das
    mínimas diárias. `inicio` e `fim` (meses) completam a grade: mês sem nenhuma hora fica inválido.
    """
    h = horario.drop_duplicates("datahora_utc").copy()
    if h.empty:
        grade = pd.date_range(inicio, fim, freq="MS")
        vazio = pd.DataFrame({"mes": grade, "chuva_mm_dia": np.nan, "chuva_total_mm": np.nan, "temp_max_c": np.nan,
                              "temp_min_c": np.nan, "pct_horas_chuva": 0.0, "mes_valido": False})
        return vazio
    local = h["datahora_utc"] + pd.Timedelta(hours=config.FUSO_INMET_HORAS)
    h["dia"] = local.dt.floor("D")
    h["mes"] = local.dt.to_period("M").dt.to_timestamp()
    diario = h.groupby("dia").agg(tmax=("temp_max_c", "max"), tmin=("temp_min_c", "min"))
    diario["mes"] = diario.index.to_period("M").to_timestamp()
    por_mes = h.groupby("mes").agg(horas_chuva=("chuva_mm", "count"), chuva_total_mm=("chuva_mm", "sum"))
    por_mes["temp_max_c"] = diario.groupby("mes")["tmax"].mean()
    por_mes["temp_min_c"] = diario.groupby("mes")["tmin"].mean()
    grade = pd.date_range(inicio or por_mes.index.min(), fim or por_mes.index.max(), freq="MS")
    mensal = por_mes.reindex(grade)
    mensal.index.name = "mes"
    dias = mensal.index.days_in_month
    mensal["horas_chuva"] = mensal["horas_chuva"].fillna(0)
    mensal["pct_horas_chuva"] = mensal["horas_chuva"] / (24 * dias)
    mensal["mes_valido"] = mensal["pct_horas_chuva"] >= minimo_horas - 1e-12
    mensal["chuva_mm_dia"] = mensal["chuva_total_mm"] / dias
    for coluna in ("chuva_total_mm", "chuva_mm_dia", "temp_max_c", "temp_min_c"):
        mensal.loc[~mensal["mes_valido"], coluna] = np.nan
    return mensal.reset_index()[["mes", "chuva_mm_dia", "chuva_total_mm", "temp_max_c", "temp_min_c",
                                 "pct_horas_chuva", "mes_valido"]]


def validar_power_inmet(power, inmet):
    """NASA POWER contra INMET, por estação com ponto correspondente (config.ESTACOES_INMET).

    Só meses válidos nas duas fontes. Devolve, por estação: meses em comum, correlação da chuva mensal,
    correlação das anomalias (climatologia de 2015 a 2022 sobre os mesmos meses em comum) e viés médio
    (POWER − INMET, em mm/dia).
    """
    linhas = []
    for estacao, ponto in config.ESTACOES_INMET.items():
        if ponto is None:
            continue
        a = power[power["ponto"] == ponto].set_index("mes")["chuva_mm_dia"].dropna()
        i = inmet[(inmet["estacao"] == estacao) & inmet["mes_valido"]].set_index("mes")["chuva_mm_dia"].dropna()
        comum = a.index.intersection(i.index).sort_values()
        linha = {"estacao": estacao, "ponto": ponto, "meses_em_comum": len(comum),
                 "primeiro_mes_comum": f"{comum.min():%Y-%m}" if len(comum) else "",
                 "ultimo_mes_comum": f"{comum.max():%Y-%m}" if len(comum) else "",
                 "corr_chuva": np.nan, "corr_anomalia": np.nan, "vies_mm_dia": np.nan}
        if len(comum) >= 3:
            a, i = a.loc[comum], i.loc[comum]
            linha["corr_chuva"] = float(a.corr(i))
            linha["corr_anomalia"] = float(anomalia_mensal(a, config.ANO_CLIMATOLOGIA_FIM).corr(
                anomalia_mensal(i, config.ANO_CLIMATOLOGIA_FIM)))
            linha["vies_mm_dia"] = float((a - i).mean())
        linhas.append(linha)
    return pd.DataFrame(linhas, columns=["estacao", "ponto", "meses_em_comum", "primeiro_mes_comum", "ultimo_mes_comum",
                                         "corr_chuva", "corr_anomalia", "vies_mm_dia"])

