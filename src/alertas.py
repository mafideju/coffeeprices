"""Política de alertas conservadores da Fase D (pré-registro 3.4, adendos 3.6 e 3.7).

Funções puras, sem leitura de arquivo: os limiares e os textos vêm de config e são lidos a cada chamada.
Valor ausente (None ou NaN) vira "não calculável" e nunca muda o estado.
"""
import numpy as np

import config

CLASSES = [0, 1]


def _ausente(valor):
    return valor is None or valor != valor


def _pt(valor, casas=2):
    return f"{valor:.{casas}f}".replace(".", ",")


def _aviso(codigo, texto, valor, muda_estado):
    return {"codigo": codigo, "texto": texto, "valor": valor, "muda_estado": muda_estado}


def e_janela_seca(media_climatologica):
    """Estação seca: média climatológica da janela de 3 meses menor que o limite (0,5 mm/dia aplica o A5)."""
    if _ausente(media_climatologica):
        return None
    return bool(media_climatologica < config.LIMITE_CHUVA_SECA_MM_DIA)


def avaliar_alertas(p_rf, classe_rf, classe_logistica, z_producao, meses_desde_conab,
                    atraso_clima_bahia_meses, z_chuva_3m, janela_seca):
    """Estado do mês e alertas A1 a A5.

    p_rf: probabilidade de alta do RF de produção. classe_rf e classe_logistica: 0 ou 1, do predict() (3.6e).
    z_producao: {variável: z}. z_chuva_3m e janela_seca: {ponto: valor} para DOM_BASILIO e PIATA.
    Devolve {"estado": str, "alertas": [{"codigo", "texto", "valor", "muda_estado"}]}.
    """
    if _ausente(p_rf) or not 0 <= p_rf <= 1:
        raise ValueError(f"probabilidade de alta fora de [0, 1]: {p_rf!r}")
    textos = config.TEXTOS_ALERTAS
    avisos = []
    forca_sem_indicacao = False

    # A1: drift
    z_producao = z_producao or {}
    ausentes = [v for v, z in z_producao.items() if _ausente(z)]
    fora = {v: z for v, z in z_producao.items() if not _ausente(z) and abs(z) > config.LIMITE_DRIFT_Z}
    if fora:
        maior = max(fora.values(), key=abs)
        avisos.append(_aviso("A1", textos["A1"].format(variaveis=", ".join(fora), limite=config.LIMITE_DRIFT_Z,
                                                        valor=_pt(abs(maior))), abs(maior), True))
        forca_sem_indicacao = True
    if ausentes:
        avisos.append(_aviso("A1", textos["A1_nc"].format(variaveis=", ".join(ausentes)), None, False))

    # A2: sinal fraco (só quando P está entre os dois limiares)
    if config.LIMIAR_QUEDA < p_rf < config.LIMIAR_ALTA:
        avisos.append(_aviso("A2", textos["A2"].format(
            valor=_pt(p_rf), limite=f"{_pt(config.LIMIAR_QUEDA)} e {_pt(config.LIMIAR_ALTA)}"), p_rf, True))

    # A3: divergência pelas classes do predict(); os limiares do estado não entram aqui
    if _ausente(classe_rf) or _ausente(classe_logistica):
        avisos.append(_aviso("A3", textos["A3_nc"], None, False))
    elif classe_rf != classe_logistica:
        avisos.append(_aviso("A3", textos["A3"].format(valor=f"RF {int(classe_rf)}, logística {int(classe_logistica)}"),
                             f"rf={int(classe_rf)}, logistica={int(classe_logistica)}", True))
        forca_sem_indicacao = True

    # A4: dados defasados (informativo)
    if _ausente(meses_desde_conab):
        avisos.append(_aviso("A4", textos["A4_conab_nc"], None, False))
    elif meses_desde_conab > config.LIMITE_MESES_CONAB:
        avisos.append(_aviso("A4", textos["A4_conab"].format(valor=meses_desde_conab,
                                                              limite=config.LIMITE_MESES_CONAB),
                             meses_desde_conab, False))
    if _ausente(atraso_clima_bahia_meses):
        avisos.append(_aviso("A4", textos["A4_clima_nc"], None, False))
    elif atraso_clima_bahia_meses > config.LIMITE_MESES_CLIMA_BAHIA:
        avisos.append(_aviso("A4", textos["A4_clima"].format(valor=atraso_clima_bahia_meses,
                                                              limite=config.LIMITE_MESES_CLIMA_BAHIA),
                             atraso_clima_bahia_meses, False))

    # A5: chuva baixa por ponto (informativo; 3.7a: janela incompleta não é preenchida)
    z_chuva_3m, janela_seca = z_chuva_3m or {}, janela_seca or {}
    for ponto in config.PONTOS_ALERTA_CHUVA:
        z, seca = z_chuva_3m.get(ponto), janela_seca.get(ponto)
        if _ausente(z) or _ausente(seca):
            avisos.append(_aviso("A5", textos["A5_incompleta"].format(ponto=ponto), None, False))
        elif seca:
            avisos.append(_aviso("A5", textos["A5_seca"].format(ponto=ponto, limite=_pt(config.LIMITE_CHUVA_SECA_MM_DIA, 1)),
                                 z, False))
        elif z <= config.LIMITE_Z_CHUVA:
            avisos.append(_aviso("A5", textos["A5"].format(ponto=ponto, valor=_pt(z), limite=_pt(config.LIMITE_Z_CHUVA, 0)),
                                 z, False))

    if forca_sem_indicacao or config.LIMIAR_QUEDA < p_rf < config.LIMIAR_ALTA:
        estado = config.ESTADO_SEM_INDICACAO
    elif p_rf <= config.LIMIAR_QUEDA:
        estado = config.ESTADO_QUEDA
    else:
        estado = config.ESTADO_ALTA
    ordem = {"A1": 1, "A2": 2, "A3": 3, "A4": 4, "A5": 5}
    avisos.sort(key=lambda a: ordem[a["codigo"]])
    return {"estado": estado, "alertas": avisos}


def _uma_linha(X):
    if len(X) != 1:
        raise ValueError(f"esperada uma linha, recebidas {len(X)}")


def z_producao(pipeline, X):
    """z de cada variável de produção: (valor - mean_) / scale_ do StandardScaler do pipeline.

    scale_ é o desvio padrão populacional (ddof = 0), como no script 16 (adendo 3.6c).
    """
    _uma_linha(X)
    escala = pipeline.named_steps["padronizar"]
    variaveis = list(getattr(escala, "feature_names_in_", X.columns))
    valores = X[variaveis].iloc[0].to_numpy(dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = (valores - escala.mean_) / escala.scale_
    return {v: (None if not np.isfinite(valor) else float(valor)) for v, valor in zip(variaveis, z)}


def classes_dos_modelos(pipeline_rf, pipeline_logistica, X):
    """(p_rf, classe_rf, classe_logistica): P pelo predict_proba do RF; classes pelo predict() de cada pipeline.

    Nunca recalcula a classe pelos limiares 0,40 e 0,65, que valem só para o estado (adendo 3.6e).
    """
    _uma_linha(X)
    for pipeline in (pipeline_rf, pipeline_logistica):
        if list(pipeline.classes_) != CLASSES:
            raise ValueError("classes_ diferente de [0, 1]")
    p_rf = float(pipeline_rf.predict_proba(X)[0, 1])
    return p_rf, int(pipeline_rf.predict(X)[0]), int(pipeline_logistica.predict(X)[0])
