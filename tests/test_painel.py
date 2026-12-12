"""Testes de apresentação da US6; o painel usa apenas artefatos versionados."""
import shutil

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import config


@pytest.fixture(scope="module")
def painel():
    return AppTest.from_file(str(config.RAIZ / "app" / "painel.py"), default_timeout=90).run()


def textos(painel):
    elementos = [*painel.markdown, *painel.caption, *painel.info, *painel.warning, *painel.success, *painel.error,
                 *painel.header, *painel.subheader, *painel.text]
    return [e.value for e in elementos]


def test_painel_sem_excecao_e_com_5_abas(painel):
    assert not painel.exception
    assert [t.label for t in painel.tabs][3] == "Contexto da família produtora"
    assert len(painel.tabs) == 5


def test_painel_mostra_os_4_textos_fixos(painel):
    todos = "\n".join(textos(painel))
    for fixo in config.TEXTOS_FIXOS_PAINEL:
        assert fixo in todos


def test_painel_sem_palavra_de_recomendacao(painel):
    todos = "\n".join(textos(painel))
    for fixo in config.TEXTOS_FIXOS_PAINEL:
        todos = todos.replace(fixo, "")
    for palavra in ("comprar", "vender", "segurar", "estocar"):
        assert palavra not in todos.lower()


def test_painel_nao_pede_dado_da_propriedade(painel):
    assert not painel.text_input and not painel.number_input and not painel.text_area


def test_painel_mostra_estado_e_variaveis_do_resumo(painel):
    todos = "\n".join(textos(painel))
    assert "Estado do mês:" in todos
    resumo = pd.read_csv(config.TABELAS / "modelo_producao_resumo_faseD.csv", dtype=str)
    for variavel in resumo[resumo["item"] == "variavel"]["nome"]:
        assert variavel in todos


def test_painel_contexto_mostra_janela_do_a5(painel):
    assert "2026-07, 2026-08, 2026-09" in "\n".join(textos(painel))


def test_painel_sem_resumo_mostra_o_script_21_e_nao_quebra(monkeypatch, tmp_path):
    copia = tmp_path / "tabelas"
    shutil.copytree(config.TABELAS, copia, ignore=shutil.ignore_patterns("modelo_producao_resumo_faseD.csv"))
    monkeypatch.setattr(config, "TABELAS", copia)
    at = AppTest.from_file(str(config.RAIZ / "app" / "painel.py"), default_timeout=90).run()
    assert not at.exception
    assert any("21" in w.value and "modelo_producao_resumo_faseD" in w.value for w in at.warning)
