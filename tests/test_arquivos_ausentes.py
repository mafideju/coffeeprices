"""A falha por arquivo ausente diz o que fazer. As pastas apontam para um diretório temporário:
nenhum teste move, renomeia ou apaga arquivo real de dados/."""
import pytest

import config
from conftest import ARQUIVOS, ARQUIVOS_COLETADOS, ARQUIVOS_PLANILHA, exigir_arquivo


@pytest.fixture
def pastas_vazias(tmp_path, monkeypatch):
    for atributo in ("DADOS_BRUTOS", "DADOS_PROCESSADOS", "TABELAS"):
        pasta = tmp_path / atributo
        pasta.mkdir()
        monkeypatch.setattr(config, atributo, pasta)
    return tmp_path


def falha_de(nome):
    with pytest.raises(pytest.fail.Exception) as erro:
        exigir_arquivo(nome)
    return str(erro.value)


@pytest.mark.parametrize("nome", sorted(ARQUIVOS_COLETADOS))
def test_arquivos_dos_scripts_01_a_04_pedem_restaurar_o_snapshot(pastas_vazias, nome):
    script = ARQUIVOS[nome][1]
    assert falha_de(nome) == (
        f"{nome} não encontrado: restaure o snapshot de dados/brutos/ (README, seção Reprodução). "
        f"Recoletar com o script {script} traz meses novos e pode mudar os números do relatório."
    )


@pytest.mark.parametrize("nome", sorted(ARQUIVOS_PLANILHA))
def test_arabica_e_robusta_pedem_o_script_05(pastas_vazias, nome):
    assert falha_de(nome) == f"{nome} não encontrado: rode o script 05 (lê a planilha local do Banco Mundial)."


@pytest.mark.parametrize(
    "nome", sorted(set(ARQUIVOS) - ARQUIVOS_COLETADOS - ARQUIVOS_PLANILHA)
)
def test_arquivos_processados_e_tabelas_pedem_o_script_certo(pastas_vazias, nome):
    assert falha_de(nome) == f"{nome} não encontrado: rode o script {ARQUIVOS[nome][1]}."


def test_mensagem_nao_traz_caminho_da_maquina(pastas_vazias):
    for nome in ARQUIVOS:
        mensagem = falha_de(nome)
        assert str(pastas_vazias) not in mensagem
        assert ":\\" not in mensagem and "Users" not in mensagem


def test_arquivo_existente_e_devolvido(pastas_vazias):
    (config.DADOS_BRUTOS / "oni.csv").write_text("mes,oni\n")
    assert exigir_arquivo("oni.csv") == config.DADOS_BRUTOS / "oni.csv"
