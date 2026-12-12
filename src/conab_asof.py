"""Levantamentos da Conab: validação e variáveis com a regra "as-of" (Fase D, US3).

Só lê DataFrames; nunca grava arquivos nem usa a rede. Só valem linhas com `conferido = sim`.
"""
import numpy as np
import pandas as pd

import config

COLUNAS_VALIDACAO = ["regra", "safra", "levantamento", "valor", "limite", "resultado"]
COLUNAS_VARIAVEIS = [
    "conab_var_prod_total", "conab_bienal_arabica", "conab_safra_ref", "conab_lev_ref",
    "conab_data_divulgacao_ref", "conab_meses_desde_divulgacao",
]


def _conferido(coluna):
    return coluna.astype(str).str.strip().str.lower().eq("sim")


def _linha(regra, safra, lev, valor, limite, resultado):
    return {"regra": regra, "safra": safra, "levantamento": lev, "valor": valor, "limite": limite,
            "resultado": resultado}


def validar_levantamentos(tabela):
    """Validações da seção 1. `falha` bloqueia o dataset; `relato` só informa."""
    t = tabela.copy()
    t["data_divulgacao"] = pd.to_datetime(t["data_divulgacao"])
    t = t.sort_values(["safra", "levantamento"]).reset_index(drop=True)
    linhas = []

    duplicada = t.duplicated(["safra", "levantamento"], keep=False)
    for i, r in t.iterrows():
        linhas.append(_linha("chave_unica", r["safra"], r["levantamento"], float(duplicada[i]), 0.0,
                             "falha" if duplicada[i] else "ok"))

    for _, r in t.iterrows():
        diferenca = abs(r["prod_arabica"] + r["prod_conilon"] - r["prod_total"])
        ok = bool(pd.notna(diferenca) and round(float(diferenca), 6) <= config.TOLERANCIA_SOMA_CONAB)
        linhas.append(_linha("soma_arabica_conilon", r["safra"], r["levantamento"], float(diferenca),
                             config.TOLERANCIA_SOMA_CONAB, "ok" if ok else "falha"))

    anterior = None
    for _, r in t.iterrows():
        if anterior is None:
            dias, ok = 0.0, True
        else:
            dias = float((r["data_divulgacao"] - anterior).days)
            ok = dias >= 0
        linhas.append(_linha("datas_em_ordem", r["safra"], r["levantamento"], dias, 0.0, "ok" if ok else "falha"))
        anterior = r["data_divulgacao"]

    ultimo_da_safra = t.sort_values("levantamento").groupby("safra").tail(1).set_index("safra")[["prod_total", "prod_arabica"]]
    for _, r in t.iterrows():
        if (r["safra"] - 1) in ultimo_da_safra.index:
            for coluna, regra in (("prod_total", "revisao_anterior"), ("prod_arabica", "revisao_anterior_arabica")):
                if pd.notna(r[coluna + "_anterior"]):
                    valor = float(r[coluna + "_anterior"] - ultimo_da_safra.loc[r["safra"] - 1, coluna])
                    linhas.append(_linha(regra, r["safra"], r["levantamento"], valor, np.nan, "relato"))

    if len(t):
        chaves = set(zip(t["safra"], t["levantamento"]))
        primeira = (t["safra"].iloc[0], t["levantamento"].iloc[0])
        ultima = (t["safra"].iloc[-1], t["levantamento"].iloc[-1])
        for safra in range(int(primeira[0]), int(ultima[0]) + 1):
            for lev in range(1, 5):
                if (safra, lev) < primeira or (safra, lev) > ultima or (safra, lev) in chaves:
                    continue
                linhas.append(_linha("levantamento_faltante", safra, lev, np.nan, np.nan, "relato"))

    ok_conferido = _conferido(t["conferido"])
    for i, r in t.iterrows():
        linhas.append(_linha("conferido", r["safra"], r["levantamento"], float(ok_conferido[i]), 1.0,
                             "ok" if ok_conferido[i] else "falha"))

    if len(t):
        linhas.append(_linha("cobertura", t["safra"].iloc[-1], t["levantamento"].iloc[-1], float(len(t)),
                             np.nan, "relato"))
    return pd.DataFrame(linhas, columns=COLUNAS_VALIDACAO)


def variaveis_conab(meses, levantamentos):
    """Regra as-of: para cada mês, o levantamento de maior (data_divulgacao, safra, levantamento)
    com data_divulgacao <= último dia do mês. Mês sem levantamento fica ausente."""
    t = levantamentos.copy()
    if not _conferido(t["conferido"]).all():
        raise ValueError("há levantamento com conferido diferente de sim; só dado conferido pelo autor entra")
    t["data_divulgacao"] = pd.to_datetime(t["data_divulgacao"])
    t = t.sort_values(["data_divulgacao", "safra", "levantamento"]).reset_index(drop=True)

    linhas = []
    for mes in pd.to_datetime(pd.Series(list(meses))):
        mes = mes.to_period("M").to_timestamp()
        ultimo_dia = mes + pd.offsets.MonthEnd(0)
        vigentes = t[t["data_divulgacao"] <= ultimo_dia]
        if vigentes.empty:
            linhas.append({"mes": mes, **{c: np.nan for c in COLUNAS_VARIAVEIS}})
            continue
        r = vigentes.iloc[-1]
        divulgacao = r["data_divulgacao"]
        anterior_arabica = r["prod_arabica_anterior"]
        if pd.isna(anterior_arabica):
            # 2021/2 e 2022/2: o anterior do arábica não está no texto; vale o do levantamento anterior da mesma safra
            mesma_safra = vigentes[(vigentes["safra"] == r["safra"]) & vigentes["prod_arabica_anterior"].notna()]
            anterior_arabica = mesma_safra.iloc[-1]["prod_arabica_anterior"] if len(mesma_safra) else np.nan
        sinal = np.sign(r["prod_arabica"] - anterior_arabica)
        linhas.append({
            "mes": mes,
            "conab_var_prod_total": 100.0 * (r["prod_total"] / r["prod_total_anterior"] - 1.0),
            "conab_bienal_arabica": float(sinal),
            "conab_safra_ref": r["safra"],
            "conab_lev_ref": r["levantamento"],
            "conab_data_divulgacao_ref": divulgacao,
            "conab_meses_desde_divulgacao": (mes.year - divulgacao.year) * 12 + (mes.month - divulgacao.month),
        })
    return pd.DataFrame(linhas, columns=["mes"] + COLUNAS_VARIAVEIS)


def trocas_de_sinal(serie):
    """H5: quantas vezes a variação anual muda de sinal. Zero e ausente não têm sinal e são ignorados."""
    s = pd.Series(serie, dtype=float).dropna()
    sinais = np.sign(s[s != 0].to_numpy())
    return int((sinais[1:] != sinais[:-1]).sum()) if len(sinais) > 1 else 0
