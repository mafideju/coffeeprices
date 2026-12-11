"""Política de alertas (Fase D, US2): só dados sintéticos; nenhum arquivo de dados/ é lido ou gravado.

Limiares e textos vêm de config (pré-registro 3.4 e adendos 3.6 e 3.7); aqui se confere cada borda e a precedência.
"""
import pathlib

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import alertas
import config

QUEDA, ALTA, SEM = config.ESTADO_QUEDA, config.ESTADO_ALTA, config.ESTADO_SEM_INDICACAO
PONTOS = config.PONTOS_ALERTA_CHUVA


def avaliar(p=0.50, classe_rf=1, classe_log=1, z=None, conab=3, clima=1, z_chuva=None, seca=None):
    """Chamada com tudo neutro; cada teste muda só o que quer provar."""
    return alertas.avaliar_alertas(
        p_rf=p, classe_rf=classe_rf, classe_logistica=classe_log,
        z_producao={"var_a": 0.5, "var_b": -1.0} if z is None else z,
        meses_desde_conab=conab, atraso_clima_bahia_meses=clima,
        z_chuva_3m={p_: 0.0 for p_ in PONTOS} if z_chuva is None else z_chuva,
        janela_seca={p_: False for p_ in PONTOS} if seca is None else seca)


def codigos(resultado, so_muda_estado=False):
    return [a["codigo"] for a in resultado["alertas"] if a["muda_estado"] or not so_muda_estado]


# --- estado a partir de P (borda pertence ao estado extremo) ---

@pytest.mark.parametrize("p, esperado", [
    (0.0, QUEDA), (0.39, QUEDA), (0.40, QUEDA), (0.4001, SEM), (0.50, SEM), (0.6499, SEM),
    (0.65, ALTA), (0.90, ALTA), (1.0, ALTA)])
def test_estado_pelas_bordas_de_p(p, esperado):
    assert avaliar(p=p)["estado"] == esperado


def test_a2_so_aparece_na_faixa_do_meio_e_muda_o_estado():
    meio = avaliar(p=0.50)
    assert "A2" in codigos(meio, so_muda_estado=True)
    assert "A2" not in codigos(avaliar(p=0.40)) and "A2" not in codigos(avaliar(p=0.65))


def test_p_fora_de_zero_a_um_e_erro():
    with pytest.raises(ValueError):
        avaliar(p=1.2)
    with pytest.raises(ValueError):
        avaliar(p=None)


# --- A1 (drift) e A3 (divergência) forçam "sem indicação" ---

@pytest.mark.parametrize("z, dispara", [(3.0, False), (-3.0, False), (3.0001, True), (-3.5, True), (0.0, False)])
def test_a1_dispara_com_modulo_de_z_maior_que_3(z, dispara):
    r = avaliar(p=0.90, z={"var_a": 0.1, "var_b": z})
    assert ("A1" in codigos(r)) is dispara
    assert r["estado"] == (SEM if dispara else ALTA)


@pytest.mark.parametrize("p", [0.10, 0.90])
def test_a1_e_a3_prevalecem_sobre_p_fora_da_faixa(p):
    assert avaliar(p=p, z={"var_a": 4.0})["estado"] == SEM
    assert avaliar(p=p, classe_rf=1, classe_log=0)["estado"] == SEM
    assert avaliar(p=p, classe_rf=0, classe_log=1)["estado"] == SEM


def test_a3_nao_dispara_com_classes_iguais_e_a_classe_nao_depende_de_0_40_ou_0_65():
    assert "A3" not in codigos(avaliar(p=0.90, classe_rf=1, classe_log=1))
    assert "A3" not in codigos(avaliar(p=0.10, classe_rf=0, classe_log=0))
    # P = 0,45 com classes iguais a 0 (predict com limiar 0,5): sem A3 e estado "sem indicação" só por A2
    r = avaliar(p=0.45, classe_rf=0, classe_log=0)
    assert "A3" not in codigos(r) and r["estado"] == SEM


def test_a1_e_a3_mudam_o_estado_a2_tambem_a4_e_a5_nunca():
    r = avaliar(p=0.50, classe_rf=1, classe_log=0, z={"v": 9.0})
    assert set(codigos(r, so_muda_estado=True)) == {"A1", "A2", "A3"}
    r = avaliar(p=0.90, conab=9, clima=5, z_chuva={p: -2.0 for p in PONTOS})
    assert r["estado"] == ALTA
    assert not any(a["muda_estado"] for a in r["alertas"] if a["codigo"] in ("A4", "A5"))


# --- A4 (dados defasados), informativo ---

@pytest.mark.parametrize("meses, dispara", [(0, False), (6, False), (7, True), (12, True)])
def test_a4_da_conab_dispara_com_mais_de_6_meses(meses, dispara):
    r = avaliar(p=0.90, conab=meses)
    assert ("A4" in codigos(r)) is dispara and r["estado"] == ALTA


@pytest.mark.parametrize("meses, dispara", [(0, False), (2, False), (3, True), (8, True)])
def test_a4_do_clima_da_bahia_dispara_com_mais_de_2_meses(meses, dispara):
    r = avaliar(p=0.90, clima=meses)
    assert ("A4" in codigos(r)) is dispara and r["estado"] == ALTA


def test_a4_com_os_dois_motivos_gera_dois_avisos():
    assert codigos(avaliar(conab=9, clima=5)).count("A4") == 2


# --- A5 (chuva baixa na região), informativo, por ponto ---

@pytest.mark.parametrize("ponto", PONTOS)
@pytest.mark.parametrize("z, dispara", [(-0.99, False), (-1.0, True), (-2.4, True), (0.7, False)])
def test_a5_dispara_com_z_menor_ou_igual_a_menos_1_em_qualquer_ponto(ponto, z, dispara):
    z_chuva = {p: 0.0 for p in PONTOS}
    z_chuva[ponto] = z
    r = avaliar(p=0.90, z_chuva=z_chuva)
    avisos = [a for a in r["alertas"] if a["codigo"] == "A5"]
    assert bool(avisos) is dispara and r["estado"] == ALTA
    if dispara:
        assert ponto in avisos[0]["texto"] and avisos[0]["valor"] == z and not avisos[0]["muda_estado"]


def test_a5_nao_se_aplica_na_estacao_seca_e_a_mensagem_diz_isso():
    z_chuva = {"DOM_BASILIO": -2.0, "PIATA": -2.0}
    r = avaliar(z_chuva=z_chuva, seca={"DOM_BASILIO": True, "PIATA": False})
    por_ponto = {("DOM_BASILIO" if "DOM_BASILIO" in a["texto"] else "PIATA"): a
                 for a in r["alertas"] if a["codigo"] == "A5"}
    assert "não se aplica" in por_ponto["DOM_BASILIO"]["texto"] and "seca" in por_ponto["DOM_BASILIO"]["texto"]
    assert "não se aplica" not in por_ponto["PIATA"]["texto"]


def test_limite_da_estacao_seca_e_estrito_0_5_aplica():
    assert alertas.e_janela_seca(0.5) is False
    assert alertas.e_janela_seca(0.4999) is True
    assert alertas.e_janela_seca(2.3) is False


@pytest.mark.parametrize("ausente", [None, float("nan")])
def test_valor_ausente_vira_nao_calculavel_sem_mudar_o_estado(ausente):
    r = avaliar(p=0.90, z_chuva={"DOM_BASILIO": ausente, "PIATA": 0.0})
    aviso = [a for a in r["alertas"] if a["codigo"] == "A5"]
    assert len(aviso) == 1 and "janela incompleta" in aviso[0]["texto"] and aviso[0]["valor"] is None
    assert "não calculável" in aviso[0]["texto"] and not aviso[0]["muda_estado"]
    assert r["estado"] == ALTA
    r = avaliar(p=0.90, conab=ausente, clima=ausente)
    assert codigos(r).count("A4") == 2 and all(a["valor"] is None for a in r["alertas"] if a["codigo"] == "A4")
    assert r["estado"] == ALTA
    r = avaliar(p=0.90, classe_rf=ausente)
    assert "A3" in codigos(r) and r["estado"] == ALTA


def test_a5_com_ponto_ausente_no_dicionario_tambem_e_nao_calculavel():
    r = avaliar(z_chuva={"PIATA": 0.0}, seca={"PIATA": False})
    assert any(a["codigo"] == "A5" and "DOM_BASILIO" in a["texto"] and a["valor"] is None for a in r["alertas"])


# --- limiares e textos vêm de config ---

def test_monkeypatch_nos_limiares_muda_o_resultado(monkeypatch):
    assert avaliar(p=0.66)["estado"] == ALTA
    monkeypatch.setattr(config, "LIMIAR_ALTA", 0.70)
    assert avaliar(p=0.66)["estado"] == SEM
    monkeypatch.setattr(config, "LIMIAR_QUEDA", 0.20)
    assert avaliar(p=0.30)["estado"] == SEM
    monkeypatch.setattr(config, "LIMITE_DRIFT_Z", 5)
    assert "A1" not in codigos(avaliar(z={"v": 4.0}))
    monkeypatch.setattr(config, "LIMITE_MESES_CONAB", 12)
    assert "A4" not in codigos(avaliar(conab=9))
    monkeypatch.setattr(config, "LIMITE_MESES_CLIMA_BAHIA", 6)
    assert "A4" not in codigos(avaliar(clima=5))
    monkeypatch.setattr(config, "LIMITE_Z_CHUVA", -3)
    assert "A5" not in codigos(avaliar(z_chuva={p: -2.0 for p in PONTOS}))


def test_texto_do_alerta_vem_do_config(monkeypatch):
    monkeypatch.setitem(config.TEXTOS_ALERTAS, "A3", "texto trocado {valor}")
    a3 = [a for a in avaliar(classe_rf=1, classe_log=0)["alertas"] if a["codigo"] == "A3"][0]
    assert a3["texto"].startswith("texto trocado")


def test_os_quatro_textos_fixos_e_os_estados_estao_literalmente_no_preregistro():
    texto = pathlib.Path(config.RAIZ / "docs" / "preregistro-faseD.md").read_text(encoding="utf-8")
    assert len(config.TEXTOS_FIXOS_PAINEL) == 4
    for fixo in config.TEXTOS_FIXOS_PAINEL:
        assert f'"{fixo}"' in texto, fixo
    for estado in (QUEDA, ALTA, SEM):
        assert f'"{estado[0].upper() + estado[1:]}"' in texto, estado


def test_limiares_do_config_sao_os_do_preregistro():
    assert (config.LIMIAR_QUEDA, config.LIMIAR_ALTA, config.LIMITE_DRIFT_Z) == (0.40, 0.65, 3)
    assert (config.LIMITE_MESES_CONAB, config.LIMITE_MESES_CLIMA_BAHIA) == (6, 2)
    assert (config.LIMITE_Z_CHUVA, config.LIMITE_CHUVA_SECA_MM_DIA, config.JANELA_CHUVA_MESES) == (-1, 0.5, 3)
    assert PONTOS == ("DOM_BASILIO", "PIATA")


# --- adendo 3.6c: z com desvio padrão populacional (ddof = 0) ---

def pipeline_de_brinquedo():
    X = pd.DataFrame({"a": [1.0, 2.0, 4.0, 8.0, 9.0, 12.0], "b": [5.0, 3.0, 9.0, 1.0, 7.0, 2.0]})
    y = [0, 0, 1, 0, 1, 1]
    pipe = Pipeline([("padronizar", StandardScaler()), ("modelo", LogisticRegression())]).fit(X, y)
    return pipe, X


def test_z_producao_usa_desvio_populacional_ddof_0():
    pipe, X = pipeline_de_brinquedo()
    linha = pd.DataFrame({"a": [20.0], "b": [-4.0]})
    z = alertas.z_producao(pipe, linha)
    for coluna in ("a", "b"):
        manual = (linha[coluna].iloc[0] - X[coluna].mean()) / X[coluna].std(ddof=0)
        errado = (linha[coluna].iloc[0] - X[coluna].mean()) / X[coluna].std(ddof=1)
        assert z[coluna] == pytest.approx(manual, abs=1e-12)
        assert abs(z[coluna] - errado) > 1e-3
    assert list(z) == ["a", "b"]


def test_z_producao_exige_uma_linha():
    pipe, X = pipeline_de_brinquedo()
    with pytest.raises(ValueError):
        alertas.z_producao(pipe, X)


# --- adendo 3.6e: as classes vêm do predict(), nunca dos limiares 0,40 e 0,65 ---

class Brinquedo:
    """Estimador de brinquedo: P fixa e classe do predict() escolhida por um corte próprio."""

    classes_ = np.array([0, 1])

    def __init__(self, proba, corte=0.5):
        self.proba, self.corte = proba, corte

    def predict_proba(self, X):
        return np.tile([1 - self.proba, self.proba], (len(X), 1))

    def predict(self, X):
        return np.full(len(X), int(self.proba >= self.corte))


def test_classes_dos_modelos_p_0_45_da_classe_0_pelo_predict():
    X = pd.DataFrame({"a": [1.0]})
    p, classe_rf, classe_log = alertas.classes_dos_modelos(Brinquedo(0.45), Brinquedo(0.45), X)
    assert p == pytest.approx(0.45) and classe_rf == 0 and classe_log == 0
    assert isinstance(classe_rf, int) and classe_rf in (0, 1)


def test_classes_dos_modelos_respeita_um_predict_que_devolve_1_com_p_0_45():
    X = pd.DataFrame({"a": [1.0]})
    p, classe_rf, classe_log = alertas.classes_dos_modelos(Brinquedo(0.45, corte=0.40), Brinquedo(0.45), X)
    assert p == pytest.approx(0.45) and classe_rf == 1 and classe_log == 0


@pytest.mark.parametrize("proba", [0.30, 0.40, 0.50, 0.65, 0.70])
def test_nenhuma_classe_e_recalculada_pelos_limiares_do_estado(proba):
    X = pd.DataFrame({"a": [1.0]})
    _, classe_rf, classe_log = alertas.classes_dos_modelos(Brinquedo(proba), Brinquedo(proba), X)
    assert classe_rf == classe_log == int(proba >= 0.5)


def test_classes_dos_modelos_exige_classes_0_e_1():
    ruim = Brinquedo(0.5)
    ruim.classes_ = np.array([1, 2])
    with pytest.raises(ValueError):
        alertas.classes_dos_modelos(ruim, Brinquedo(0.5), pd.DataFrame({"a": [1.0]}))


# --- Gravação do politica_alertas_teste.csv pelo script 21 (nunca regrava, nunca espera resposta) ---

@pytest.fixture()
def script21(tmp_path, monkeypatch):
    import importlib
    modulo = importlib.import_module("21_avaliar_blocos")
    monkeypatch.setattr(config, "TABELAS", tmp_path)

    def sem_terminal(*args, **kwargs):
        raise AssertionError("o script 21 não pode chamar input()")

    monkeypatch.setattr("builtins.input", sem_terminal)
    return modulo


def tabela_exemplo(valor=0.2):
    return pd.DataFrame({"mes": ["2023-01"], "proba_alta_rf": [valor], "estado": [QUEDA]})


def test_politica_nova_e_gravada(script21, tmp_path):
    script21.gravar_politica_teste(tabela_exemplo())
    assert (tmp_path / "politica_alertas_teste.csv").exists()


def test_politica_identica_nao_e_regravada(script21, tmp_path, capsys):
    script21.gravar_politica_teste(tabela_exemplo())
    caminho = tmp_path / "politica_alertas_teste.csv"
    antes = caminho.stat().st_mtime_ns
    script21.gravar_politica_teste(tabela_exemplo())
    assert caminho.stat().st_mtime_ns == antes
    assert "idêntico" in capsys.readouterr().out


def test_politica_diferente_termina_com_erro_sem_input_e_sem_regravar(script21, tmp_path, capsys):
    script21.gravar_politica_teste(tabela_exemplo(0.2))
    caminho = tmp_path / "politica_alertas_teste.csv"
    original = caminho.read_bytes()
    with pytest.raises(SystemExit) as saida:
        script21.gravar_politica_teste(tabela_exemplo(0.3))
    assert saida.value.code not in (0, None)
    assert caminho.read_bytes() == original
    mensagem = capsys.readouterr().out
    assert "ERRO" in mensagem and "não foi regravado" in mensagem


def test_script_21_nao_usa_input():
    texto = (pathlib.Path(config.__file__).parent / "21_avaliar_blocos.py").read_text(encoding="utf-8")
    assert "input(" not in texto
