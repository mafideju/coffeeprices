"""Fase D, script 18: clima da Bahia (NASA POWER e INMET).

NASA POWER (DOM_BASILIO, PIATA, BRUMADO, de 2015-01 ao último mês disponível) -> dados/brutos/clima_pontos_bahia.csv.
INMET (estações A433, A430 e, opcional, A425; ZIPs anuais de 2015 a 2026) -> dados/brutos/inmet/ (só os CSV das
estações), dados/brutos/inmet_mensal.csv e relatorio/tabelas/inmet_completude.csv.

`--offline` nunca usa a rede: lê primeiro dados/brutos/inmet/ e clima_pontos_bahia.csv e, só se faltar o CSV de uma
estação, extrai do ZIP que já está na pasta de cache (adendo 3.7e). O clima da Bahia dos alertas A4 e A5 vem do NASA
POWER; o INMET serve só para a validação e para o contexto (adendo 3.7c). Meses depois de 2026-06 nunca alimentam o modelo.
Só grava nomes novos; nunca arquivos das Fases A a C.
"""
import argparse
import hashlib
import io
import re
import sys
import time
import zipfile

import numpy as np
import pandas as pd
import requests

import clima_bahia
import config

URL_POWER = "https://power.larc.nasa.gov/api/temporal/monthly/point"
SAIDAS_PERMITIDAS = {"clima_pontos_bahia.csv", "inmet_mensal.csv", "inmet_completude.csv", "inmet_arquivos.csv"}
TENTATIVAS = 6
PADRAO_ARQUIVO = re.compile(r"^INMET_[A-Z]{2}_[A-Z]{2}_(A\d{3})_.*_\d{2}-\d{2}-(\d{4})_A_\d{2}-\d{2}-\d{4}\.CSV$", re.I)
MANIFESTO = config.PASTA_INMET / "inmet_arquivos.csv"
COLUNAS_MANIFESTO = ["ano", "estacao", "arquivo", "zip_sha256", "zip_bytes", "zip_url"]


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def verificar_gravacao(caminho):
    if caminho.name not in SAIDAS_PERMITIDAS:
        parar(f"tentativa de gravar {caminho.name}, que não é um nome novo deste script")
    return caminho


# ------------------------------------------------------------------ NASA POWER

def baixar_ponto(nome, latitude, longitude):
    parametros = {"start": config.ANO_BAHIA_INICIO, "end": config.ANO_FIM, "latitude": latitude,
                  "longitude": longitude, "community": "ag", "parameters": "PRECTOTCORR,T2M_MIN,T2M_MAX",
                  "format": "json"}
    for tentativa in range(1, TENTATIVAS + 1):
        try:
            resposta = requests.get(URL_POWER, params=parametros, timeout=120)
            resposta.raise_for_status()
            return clima_bahia.power_json_para_tabela(resposta.json(), nome)
        except (requests.RequestException, ValueError, KeyError) as erro:
            print(f"  tentativa {tentativa} de {TENTATIVAS} falhou ({type(erro).__name__})")
            if tentativa == TENTATIVAS:
                parar(f"NASA POWER: não foi possível baixar {nome}")
            time.sleep(5 * tentativa)


def obter_pontos(offline):
    destino = verificar_gravacao(config.DADOS_BRUTOS / "clima_pontos_bahia.csv")
    if offline:
        if not destino.exists():
            parar(f"{destino.name} não encontrado: restaure o snapshot de dados/brutos/ ou rode sem --offline.")
        print(f"NASA POWER (--offline): lido {destino.name}, nada foi baixado.")
        return pd.read_csv(destino, parse_dates=["mes"])
    partes = []
    for nome, (latitude, longitude) in config.PONTOS_BAHIA.items():
        print(f"Baixando {nome} (NASA POWER)...")
        partes.append(baixar_ponto(nome, latitude, longitude))
        time.sleep(1)
    pontos = pd.concat(partes, ignore_index=True)
    pontos.to_csv(destino, index=False)
    print(f"Gravado: {destino.name} ({len(pontos)} linhas)")
    return pontos


def resumo_pontos(pontos):
    print("\nNASA POWER por ponto (chuva_mm_dia):")
    for nome in config.PONTOS_BAHIA:
        p = pontos[pontos["ponto"] == nome].set_index("mes").sort_index()
        com_dado = p["chuva_mm_dia"].dropna()
        print(f"  {nome:12s} {len(p)} meses, de {p.index.min():%Y-%m} a {p.index.max():%Y-%m}; "
              f"último mês com chuva {com_dado.index.max():%Y-%m}; ausentes: chuva {int(p['chuva_mm_dia'].isna().sum())}, "
              f"temp_min {int(p['temp_min_c'].isna().sum())}, temp_max {int(p['temp_max_c'].isna().sum())}")
    print("\nPares de pontos na mesma célula da grade (séries idênticas)?")
    nomes = list(config.PONTOS_BAHIA)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            sa = pontos[pontos["ponto"] == a].set_index("mes")[["chuva_mm_dia", "temp_min_c", "temp_max_c"]].sort_index()
            sb = pontos[pontos["ponto"] == b].set_index("mes")[["chuva_mm_dia", "temp_min_c", "temp_max_c"]].sort_index()
            comum = sa.index.intersection(sb.index)
            iguais = sa.loc[comum].equals(sb.loc[comum])
            dif = float((sa.loc[comum]["chuva_mm_dia"] - sb.loc[comum]["chuva_mm_dia"]).abs().max())
            print(f"  {a} e {b}: " + ("IDÊNTICAS (mesma célula)" if iguais else f"diferentes (diferença máxima da chuva {dif:.3f} mm/dia)"))


# ------------------------------------------------------------------ INMET

def sha256_de(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for pedaco in iter(lambda: f.read(1 << 20), b""):
            h.update(pedaco)
    return h.hexdigest()


def zip_valido(caminho):
    if not caminho.exists():
        return False
    try:
        with zipfile.ZipFile(caminho) as z:
            return z.testzip() is None
    except (zipfile.BadZipFile, OSError):
        return False


def baixar_zip(ano):
    """Baixa o ZIP do ano para a pasta de cache (fora do repositório), retomando de onde parou. None se falhar."""
    config.PASTA_CACHE_INMET.mkdir(parents=True, exist_ok=True)
    destino = config.PASTA_CACHE_INMET / f"{ano}.zip"
    if zip_valido(destino):
        return destino
    url = config.URL_INMET_ZIP.format(ano=ano)
    parcial = destino.with_suffix(".part")
    for tentativa in range(1, TENTATIVAS + 1):
        try:
            baixado = parcial.stat().st_size if parcial.exists() else 0
            cabecalho = {"Range": f"bytes={baixado}-"} if baixado else {}
            with requests.get(url, headers=cabecalho, stream=True, timeout=120) as r:
                if r.status_code == 416:        # já estava inteiro
                    break
                r.raise_for_status()
                modo = "ab" if (baixado and r.status_code == 206) else "wb"
                with open(parcial, modo) as f:
                    for pedaco in r.iter_content(1 << 20):
                        f.write(pedaco)
            parcial.replace(destino)
            if zip_valido(destino):
                return destino
            destino.unlink()
            print(f"  {ano}: ZIP incompleto ou corrompido; tentando de novo")
        except (requests.RequestException, OSError) as erro:
            print(f"  {ano}: tentativa {tentativa} de {TENTATIVAS} interrompida ({type(erro).__name__})")
            time.sleep(3 * tentativa)
    if parcial.exists() and zip_valido(parcial):
        parcial.replace(destino)
        return destino
    return None


def arquivos_do_zip(caminho_zip):
    """{estação: (nome do arquivo, bytes)} das estações de interesse que estão no ZIP."""
    achados = {}
    with zipfile.ZipFile(caminho_zip) as z:
        for membro in z.namelist():
            nome = membro.rsplit("/", 1)[-1]
            achou = PADRAO_ARQUIVO.match(nome)
            if achou and achou.group(1).upper() in config.ESTACOES_INMET:
                achados[achou.group(1).upper()] = (nome, z.read(membro))
    return achados


def ler_manifesto():
    if not MANIFESTO.exists():
        return pd.DataFrame(columns=COLUNAS_MANIFESTO)
    return pd.read_csv(MANIFESTO, dtype=str, keep_default_na=False)


def gravar_manifesto(manifesto):
    verificar_gravacao(MANIFESTO)
    manifesto = manifesto.sort_values(["ano", "estacao"]).reset_index(drop=True)
    manifesto.to_csv(MANIFESTO, index=False)


def processar_zip(ano, caminho_zip, manifesto):
    """Copia para dados/brutos/inmet/ só os CSV das estações e registra o SHA-256 do ZIP no manifesto."""
    sha = sha256_de(caminho_zip)
    tamanho = caminho_zip.stat().st_size
    achados = arquivos_do_zip(caminho_zip)
    config.PASTA_INMET.mkdir(parents=True, exist_ok=True)
    print(f"  {ano}: SHA-256 do ZIP {sha} ({tamanho} bytes); estações no ZIP: {', '.join(sorted(achados)) or 'nenhuma'}")
    manifesto = manifesto[manifesto["ano"] != str(ano)]
    linhas = []
    for estacao in config.ESTACOES_INMET:
        nome, conteudo = achados.get(estacao, ("", None))
        if conteudo is not None:
            destino = config.PASTA_INMET / nome
            if not destino.exists() or destino.read_bytes() != conteudo:
                destino.write_bytes(conteudo)
        linhas.append({"ano": str(ano), "estacao": estacao, "arquivo": nome, "zip_sha256": sha,
                       "zip_bytes": str(tamanho), "zip_url": config.URL_INMET_ZIP.format(ano=ano)})
    return pd.concat([manifesto, pd.DataFrame(linhas)], ignore_index=True)


def obter_inmet(offline):
    """Garante os CSV das estações em dados/brutos/inmet/ e devolve {estação: [arquivos]}.

    Online: baixa (ou reaproveita do cache) os ZIPs de 2015 a 2026. Offline: nunca usa a rede; só extrai do ZIP do
    cache o ano que não está no manifesto ou cujo CSV de estação falta em dados/brutos/inmet/.
    """
    anos = list(range(config.INMET_ANO_INICIO, config.INMET_ANO_FIM + 1))
    manifesto = ler_manifesto()
    sem_zip = []
    for ano in anos:
        linhas = manifesto[manifesto["ano"] == str(ano)]
        completo = len(linhas) == len(config.ESTACOES_INMET) and all(
            (a == "") or (config.PASTA_INMET / a).exists() for a in linhas["arquivo"])
        if offline:
            if completo:
                continue
            zip_cache = config.PASTA_CACHE_INMET / f"{ano}.zip"
            if not zip_valido(zip_cache):
                sem_zip.append(ano)
                continue
            print(f"  {ano}: CSV ausente em dados/brutos/inmet/; extraindo do ZIP da pasta de cache (sem rede)")
            manifesto = processar_zip(ano, zip_cache, manifesto)
            gravar_manifesto(manifesto)
        else:
            print(f"INMET {ano}: obtendo o ZIP...")
            caminho = baixar_zip(ano)
            if caminho is None:
                sem_zip.append(ano)
                continue
            manifesto = processar_zip(ano, caminho, manifesto)
            gravar_manifesto(manifesto)
    if sem_zip:
        lista = ", ".join(str(a) for a in sem_zip)
        if offline:
            parar(f"INMET: faltam os CSV de {lista} em dados/brutos/inmet/ e não há ZIP desses anos na pasta de cache "
                  f"(config.PASTA_CACHE_INMET). Baixe os ZIPs em {config.URL_INMET_HISTORICO} e rode de novo.")
        parar(f"INMET: o download automático falhou para {lista}. Baixe os ZIPs em {config.URL_INMET_HISTORICO}, "
              f"coloque-os na pasta de cache (config.PASTA_CACHE_INMET) e rode com --offline.")
    arquivos = {e: [] for e in config.ESTACOES_INMET}
    for _, linha in manifesto.iterrows():
        if linha["arquivo"] and int(linha["ano"]) in anos:
            arquivos[linha["estacao"]].append((int(linha["ano"]), config.PASTA_INMET / linha["arquivo"]))
    return {e: [c for _, c in sorted(v)] for e, v in arquivos.items()}


def montar_mensal(arquivos):
    inicio = pd.Timestamp(config.INMET_ANO_INICIO, 1, 1)
    fim = pd.Timestamp(config.INMET_ANO_FIM, config.INMET_MES_FIM, 1)
    partes = []
    for estacao, caminhos in arquivos.items():
        if caminhos:
            horario = pd.concat([clima_bahia.ler_inmet_csv(c.read_bytes()) for c in caminhos], ignore_index=True)
        else:
            horario = pd.DataFrame(columns=["datahora_utc", "chuva_mm", "temp_max_c", "temp_min_c"])
        mensal = clima_bahia.agregar_inmet(horario, inicio=inicio, fim=fim)
        mensal.insert(0, "estacao", estacao)
        partes.append(mensal)
    return pd.concat(partes, ignore_index=True)


def completude(mensal):
    linhas = []
    for estacao, parte in mensal.groupby("estacao", sort=True):
        parte = parte.assign(ano=parte["mes"].dt.year)
        for ano, grupo in parte.groupby("ano"):
            linhas.append({"estacao": estacao, "ano": str(ano), "meses_validos": int(grupo["mes_valido"].sum()),
                           "meses_totais": len(grupo)})
        base = parte[(parte["ano"] >= config.ANO_CLIMATOLOGIA_INICIO) & (parte["ano"] <= config.ANO_CLIMATOLOGIA_FIM)]
        linhas.append({"estacao": estacao, "ano": f"{config.ANO_CLIMATOLOGIA_INICIO}-{config.ANO_CLIMATOLOGIA_FIM}",
                       "meses_validos": int(base["mes_valido"].sum()), "meses_totais": len(base)})
    tabela = pd.DataFrame(linhas)
    tabela["pct_meses_validos"] = (100 * tabela["meses_validos"] / tabela["meses_totais"]).round(2)
    return tabela


def gravar_inmet(mensal, tabela):
    destino_mensal = verificar_gravacao(config.DADOS_BRUTOS / "inmet_mensal.csv")
    saida = mensal[["estacao", "mes", "chuva_mm_dia", "chuva_total_mm", "temp_max_c", "temp_min_c",
                    "pct_horas_chuva", "mes_valido"]].sort_values(["estacao", "mes"])
    saida.to_csv(destino_mensal, index=False, date_format="%Y-%m-%d", lineterminator="\n")
    destino_tabela = verificar_gravacao(config.TABELAS / "inmet_completude.csv")
    tabela.to_csv(destino_tabela, index=False, lineterminator="\n")
    print(f"\nGravados: {destino_mensal.name} ({len(saida)} linhas) e {destino_tabela.name} ({len(tabela)} linhas)")


def imprimir_completude(tabela):
    print("\nCOMPLETUDE do INMET (meses válidos: pelo menos 80% das horas com registro de chuva):")
    resumo = tabela[tabela["ano"].str.contains("-")]
    for _, l in resumo.iterrows():
        print(f"  {l['estacao']} {l['ano']}: {l['meses_validos']} de {l['meses_totais']} meses válidos ({l['pct_meses_validos']:.1f}%)")
    print("  Por ano (meses válidos/totais):")
    for estacao, parte in tabela[~tabela["ano"].str.contains("-")].groupby("estacao"):
        print(f"   {estacao}: " + ", ".join(f"{l['ano']} {l['meses_validos']}/{l['meses_totais']}" for _, l in parte.iterrows()))


def imprimir_validacao(validacao):
    print("\nVALIDAÇÃO do NASA POWER contra o INMET (só meses válidos nas duas fontes; viés = POWER − INMET):")
    for _, l in validacao.iterrows():
        print(f"  {l['estacao']} x {l['ponto']}: {int(l['meses_em_comum'])} meses em comum; "
              f"correlação da chuva {l['corr_chuva']:.3f}; correlação das anomalias {l['corr_anomalia']:.3f}; "
              f"viés {l['vies_mm_dia']:+.3f} mm/dia")


def conferir_minimo(tabela):
    """Estação com menos de 50% de meses válidos em 2015 a 2022: relata e deve parar para perguntar ao autor."""
    resumo = tabela[tabela["ano"].str.contains("-")]
    abaixo = []
    for _, l in resumo.iterrows():
        if l["pct_meses_validos"] < 100 * config.MIN_MESES_VALIDOS_INMET:
            opcional = l["estacao"] in config.ESTACOES_INMET_OPCIONAIS
            print(f"  {'AVISO (estação opcional)' if opcional else 'ATENÇÃO'}: {l['estacao']} tem {l['pct_meses_validos']:.1f}% "
                  f"de meses válidos em {l['ano']}, abaixo de {100 * config.MIN_MESES_VALIDOS_INMET:.0f}%.")
            if not opcional:
                abaixo.append(l["estacao"])
    return abaixo


def main():
    parser = argparse.ArgumentParser(description="Clima da Bahia: NASA POWER e INMET (Fase D).")
    parser.add_argument("--offline", action="store_true", help="não usa a rede; lê só os arquivos já gravados")
    args = parser.parse_args()

    pontos = obter_pontos(args.offline)
    resumo_pontos(pontos)

    print("\nINMET:" + (" (--offline: sem rede)" if args.offline else ""))
    arquivos = obter_inmet(args.offline)
    mensal = montar_mensal(arquivos)
    tabela = completude(mensal)
    gravar_inmet(mensal, tabela)
    imprimir_completude(tabela)
    imprimir_validacao(clima_bahia.validar_power_inmet(pontos, mensal))

    print("\nMeses depois de 2026-06 nunca alimentam o modelo. O INMET serve só para validação e contexto; "
          "o A4 e o A5 usam o NASA POWER.")
    abaixo = conferir_minimo(tabela)
    if abaixo:
        parar(f"estação(ões) {', '.join(abaixo)} com menos de {100 * config.MIN_MESES_VALIDOS_INMET:.0f}% de meses "
              f"válidos em 2015 a 2022: parar e perguntar ao autor (seção 10 do prompt). As tabelas acima já foram gravadas.")


if __name__ == "__main__":
    main()
