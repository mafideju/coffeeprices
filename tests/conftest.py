"""Fixtures dos testes: só leem os dados; nenhum teste grava ou move arquivo de dados/."""
import joblib
import pandas as pd
import pytest

import config

# arquivo -> (nome da pasta no config, número do script que o gera)
ARQUIVOS = {
    "ipca_cafe_moido.csv": ("DADOS_BRUTOS", "01"),
    "cambio.csv": ("DADOS_BRUTOS", "02"),
    "clima_pontos.csv": ("DADOS_BRUTOS", "03"),
    "clima_regioes.csv": ("DADOS_BRUTOS", "03"),
    "oni.csv": ("DADOS_BRUTOS", "04"),
    "arabica.csv": ("DADOS_BRUTOS", "05"),
    "robusta.csv": ("DADOS_BRUTOS", "05"),
    "dataset_mensal.csv": ("DADOS_PROCESSADOS", "06"),
    "modelagem_treino.csv": ("DADOS_PROCESSADOS", "08"),
    "modelagem_teste.csv": ("DADOS_PROCESSADOS", "08"),
    "modelos_treinados.joblib": ("DADOS_PROCESSADOS", "09"),
    "metricas_classificacao.csv": ("TABELAS", "10"),
    "metricas_regressao.csv": ("TABELAS", "10"),
    "metricas_classificacao_completas.csv": ("TABELAS", "12"),
}
ARQUIVOS_COLETADOS = {"ipca_cafe_moido.csv", "cambio.csv", "clima_pontos.csv", "clima_regioes.csv", "oni.csv"}
ARQUIVOS_PLANILHA = {"arabica.csv", "robusta.csv"}


def mensagem_ausente(nome):
    script = ARQUIVOS[nome][1]
    if nome in ARQUIVOS_COLETADOS:
        return (f"{nome} não encontrado: restaure o snapshot de dados/brutos/ (README, seção Reprodução). "
                f"Recoletar com o script {script} traz meses novos e pode mudar os números do relatório.")
    if nome in ARQUIVOS_PLANILHA:
        return f"{nome} não encontrado: rode o script {script} (lê a planilha local do Banco Mundial)."
    return f"{nome} não encontrado: rode o script {script}."


def exigir_arquivo(nome):
    pasta = getattr(config, ARQUIVOS[nome][0])  # lida na hora, para o teste poder apontar para tmp_path
    caminho = pasta / nome
    if not caminho.exists():
        pytest.fail(mensagem_ausente(nome), pytrace=False)
    return caminho


@pytest.fixture(scope="session")
def exigir():
    return exigir_arquivo


@pytest.fixture(scope="session")
def dataset():
    return pd.read_csv(exigir_arquivo("dataset_mensal.csv"), parse_dates=["mes"]).sort_values("mes").reset_index(drop=True)


@pytest.fixture(scope="session")
def treino():
    return pd.read_csv(exigir_arquivo("modelagem_treino.csv"), parse_dates=["mes"])


@pytest.fixture(scope="session")
def teste():
    return pd.read_csv(exigir_arquivo("modelagem_teste.csv"), parse_dates=["mes"])


@pytest.fixture(scope="session")
def modelos():
    return joblib.load(exigir_arquivo("modelos_treinados.joblib"))
