"""Script 22 e painel da Fase D (US6): só leem arquivos já gerados; nada grava em dados/."""
import importlib
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

import config

RAIZ = str(config.RAIZ)
SCRIPT = config.RAIZ / "src" / "22_prever_producao.py"


@pytest.fixture(scope="module")
def prever():
    return importlib.import_module("22_prever_producao")


def rodar(*args):
    ambiente = {**os.environ, "PYTHONUTF8": "1"}
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                          encoding="utf-8", env=ambiente, cwd=RAIZ)


def test_script_nunca_le_o_conjunto_de_teste_nem_o_inmet():
    texto = SCRIPT.read_text(encoding="utf-8")
    assert "modelagem_teste" not in texto
    assert "inmet_mensal" not in texto


def test_mes_invalido_da_erro_sem_caminho_da_maquina():
    r = rodar("2026-13")
    assert r.returncode != 0
    assert "ERRO" in r.stdout and "AAAA-MM" in r.stdout
    assert RAIZ not in r.stdout + r.stderr


def test_mes_fora_do_dataset_da_erro_sem_caminho(prever):
    r = rodar("2030-01")
    assert r.returncode != 0
    assert "não existe" in r.stdout
    assert RAIZ not in r.stdout + r.stderr


def test_variavel_ausente_da_erro_e_cita_a_variavel(prever, capsys):
    dataset = pd.DataFrame({"mes": pd.to_datetime(["2026-08-01", "2026-09-01"]), "a": [1.0, np.nan], "b": [1.0, 2.0]})
    with pytest.raises(SystemExit) as saida:
        prever.escolher_mes(dataset, ["a", "b"], "2026-09")
    assert saida.value.code == 1
    texto = capsys.readouterr().out
    assert "['a']" in texto and "2026-08" in texto and RAIZ not in texto


def test_mes_padrao_e_o_ultimo_completo(prever):
    dataset = pd.read_csv(config.ARQ_DATASET_FASE_D, parse_dates=["mes"])
    variaveis = list(config.FEATURES_PRODUCAO_BASE)
    assert prever.escolher_mes(dataset, variaveis, None) == pd.Timestamp("2026-09-01")


def test_a4_e_a5_vem_so_do_nasa_power(prever):
    pontos = pd.read_csv(config.DADOS_BRUTOS / "clima_pontos_bahia.csv", parse_dates=["mes"])
    mes = pd.Timestamp("2026-09-01")
    inmet = config.DADOS_PROCESSADOS / "inmet_mensal.csv"
    antes = inmet.stat().st_mtime if inmet.exists() else None
    atraso, z, seca, janela, media = prever.clima_para_alertas(pontos, mes)
    assert atraso == 0
    assert set(z) == set(config.PONTOS_ALERTA_CHUVA)
    assert [f"{m:%Y-%m}" for m in janela["DOM_BASILIO"]] == ["2026-07", "2026-08", "2026-09"]
    assert (inmet.stat().st_mtime if inmet.exists() else None) == antes


def test_janela_incompleta_nao_e_preenchida(prever):
    pontos = pd.read_csv(config.DADOS_BRUTOS / "clima_pontos_bahia.csv", parse_dates=["mes"])
    furo = (pontos["ponto"] == "PIATA") & (pontos["mes"] == pd.Timestamp("2026-08-01"))
    pontos = pontos[~furo]
    atraso, z, seca, janela, media = prever.clima_para_alertas(pontos, pd.Timestamp("2026-09-01"))
    assert z["PIATA"] is None and janela["PIATA"] is None
    assert z["DOM_BASILIO"] is not None
    tabela = prever.contexto_chuva(pontos, pd.Timestamp("2026-09-01"), z, seca, janela, media)
    assert set(tabela[tabela["ponto"] == "PIATA"]["situacao_a5"]) == {"janela incompleta"}

