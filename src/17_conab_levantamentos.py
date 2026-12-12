"""Fase D, script 17: levantamentos da Conab (boletins "Acompanhamento da safra brasileira de café").

Lê dados/brutos/conab/boletins.csv (montado pelo autor), baixa os PDFs para dados/brutos/conab/pdf/ e grava o
SHA-256 de cada um em pdf_manifesto.csv. Regras de segurança do download:
  - o certificado nunca é desligado: se o servidor falhar no TLS, a linha é registrada como faltante e o script segue;
  - todo arquivo baixado precisa começar com %PDF-; página de verificação ou HTML é registrada como faltante e
    nunca se tenta contornar;
  - linha sem url: procura o PDF já em dados/brutos/conab/pdf/ (conab_safraAAAA_levN.pdf); se não houver, é faltante;
  - levantamentos sem PDF podem ter fonte alternativa em tabelas_xls.csv (.xls oficial da Conab): o download confere a
    assinatura OLE2 (d0cf11e0a1b11ae1) e o SHA-256 declarado, e vai para dados/brutos/conab/xls/.

`--offline` não baixa nada e só confere os arquivos já presentes (PDF e .xls); o que falta é listado, e só é erro se a
linha correspondente do conab_levantamentos.csv ficar sem arquivo local com o SHA-256 declarado.
`--extrair` lê os PDFs com pdfplumber e grava o rascunho conab_extraido.csv, sempre com conferido = não.
Só vale a tabela conab_levantamentos.csv, conferida pelo autor (conferido = sim em 100% das linhas); com ela o script
grava relatorio/tabelas/conab_validacao.csv. O script nunca preenche valor, nunca grava conferido = sim e só grava
nomes novos.
"""
import argparse
import hashlib
import re
import sys
import time

import pandas as pd
import requests

import conab_asof
import config

SAIDAS_PERMITIDAS = {"pdf_manifesto.csv", "xls_manifesto.csv", "conab_extraido.csv", "conab_extracao_problemas.csv",
                     "conab_levantamentos.csv", "conab_conferencia_automatica.csv", "conab_validacao.csv"}
ASSINATURA_XLS = bytes.fromhex("d0cf11e0a1b11ae1")
COLUNAS_TABELAS_XLS = ["safra", "levantamento", "url", "bytes", "sha256", "descricao"]
COLUNAS_MANIFESTO = ["safra", "levantamento", "arquivo", "url", "situacao", "motivo", "sha256", "bytes"]
ASSINATURA_PDF = b"%PDF-"
CABECALHOS = {"User-Agent": "cafe-ml-tcc/1.0 (trabalho academico; download dos boletins publicos da Conab)"}
TENTATIVAS = 3
PAUSA_ENTRE_DOWNLOADS = 1.0


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def verificar_gravacao(caminho):
    if caminho.name not in SAIDAS_PERMITIDAS:
        parar(f"tentativa de gravar {caminho.name}, que não é um nome novo deste script")
    return caminho


def nome_pdf(safra, levantamento):
    return f"conab_safra{int(safra)}_lev{int(levantamento)}.pdf"


def sha256_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def eh_pdf(caminho):
    with open(caminho, "rb") as f:
        return f.read(len(ASSINATURA_PDF)) == ASSINATURA_PDF


# ------------------------------------------------------------------ boletins.csv

def ler_boletins():
    if not config.ARQ_BOLETINS.exists():
        parar(f"{config.ARQ_BOLETINS.name} não encontrado em dados/brutos/conab/ (tarefa T003 do autor).")
    b = pd.read_csv(config.ARQ_BOLETINS, dtype={"url": str})
    faltam = [c for c in config.COLUNAS_BOLETINS if c not in b.columns]
    if faltam:
        parar(f"{config.ARQ_BOLETINS.name}: faltam as colunas {faltam}")
    if b.duplicated(["safra", "levantamento"]).any():
        parar(f"{config.ARQ_BOLETINS.name}: (safra, levantamento) repetido")
    if pd.to_datetime(b["data_divulgacao"], format="%Y-%m-%d", errors="coerce").isna().any():
        parar(f"{config.ARQ_BOLETINS.name}: data_divulgacao fora do formato AAAA-MM-DD ou vazia")
    return b.sort_values(["safra", "levantamento"]).reset_index(drop=True)


# ------------------------------------------------------------------ download

def descrever_html(resposta_bytes):
    texto = resposta_bytes[:200000].decode("utf-8", errors="replace")
    achado = re.search(r"<title[^>]*>(.*?)</title>", texto, re.I | re.S)
    return re.sub(r"\s+", " ", achado.group(1)).strip()[:80] if achado else "sem título"


def baixar_pdf(url, destino, assinatura=ASSINATURA_PDF, rotulo="PDF"):
    """Devolve (situacao, motivo). Nunca desliga a verificação do certificado nem tenta contornar bloqueio."""
    ultimo = "erro de rede"
    for tentativa in range(1, TENTATIVAS + 1):
        try:
            resposta = requests.get(url, headers=CABECALHOS, timeout=config.TIMEOUT_PDF_CONAB, stream=True)
        except requests.exceptions.SSLError:
            return "faltante", "certificado inválido ou erro de TLS no servidor (verificação mantida)"
        except requests.exceptions.RequestException as erro:
            ultimo = f"erro de rede ({type(erro).__name__})"
            time.sleep(3 * tentativa)
            continue
        with resposta:
            if resposta.status_code != 200:
                return "faltante", f"HTTP {resposta.status_code}"
            tipo = resposta.headers.get("Content-Type", "").split(";")[0].strip() or "sem tipo"
            iterador = resposta.iter_content(1 << 16)
            primeiro = next(iterador, b"")
            if not primeiro.startswith(assinatura):
                resto = b"".join(list(iterador)[:8])
                return "faltante", (f"não é {rotulo} (não começa com a assinatura esperada; {tipo}; "
                                    f"título: {descrever_html(primeiro + resto)})")
            parcial = destino.with_suffix(".part")
            try:
                with open(parcial, "wb") as f:
                    f.write(primeiro)
                    for bloco in iterador:
                        f.write(bloco)
            except requests.exceptions.RequestException as erro:
                parcial.unlink(missing_ok=True)
                ultimo = f"conexão interrompida ({type(erro).__name__})"
                time.sleep(3 * tentativa)
                continue
            parcial.replace(destino)
            return "baixado", ""
    return "faltante", ultimo


def manifesto_anterior():
    """{(safra, levantamento): (url, sha256)} da execução anterior, para saber se o PDF em disco veio da url atual."""
    caminho = config.PASTA_CONAB / "pdf_manifesto.csv"
    if not caminho.exists():
        return {}
    m = pd.read_csv(caminho, keep_default_na=False)
    return {(int(r["safra"]), int(r["levantamento"])): (r["url"], r["sha256"]) for _, r in m.iterrows()
            if r["situacao"] != "faltante"}


def obter_pdfs(boletins, offline):
    """Baixa (ou confere) os PDFs. Se o SBICafé devolver página de verificação, as demais linhas dele não são
    tentadas e o `main` termina com aviso (nunca se tenta contornar)."""
    config.PASTA_PDF_CONAB.mkdir(parents=True, exist_ok=True)
    anterior = manifesto_anterior()
    linhas, bloqueio = [], False
    for _, b in boletins.iterrows():
        chave = (int(b["safra"]), int(b["levantamento"]))
        arquivo = nome_pdf(*chave)
        destino = config.PASTA_PDF_CONAB / arquivo
        url = b["url"] if isinstance(b["url"], str) and b["url"].strip() else ""
        existe = destino.exists() and eh_pdf(destino)
        situacao, motivo = "faltante", ""
        if destino.exists() and not existe:
            destino.rename(destino.with_suffix(".invalido"))
            motivo = "arquivo local não começava com %PDF-; renomeado para .invalido"
        if existe:
            url_antiga, sha_antigo = anterior.get(chave, (None, None))
            veio_da_url_atual = bool(url) and url_antiga == url and sha_antigo == sha256_arquivo(destino)
            if veio_da_url_atual or not url:
                situacao = "ja_existia"
            elif offline:
                situacao = "ja_existia"
        if situacao != "ja_existia":
            if offline:
                motivo = (motivo + "; " if motivo else "") + "ausente em dados/brutos/conab/pdf/"
            elif not url:
                motivo = (motivo + "; " if motivo else "") + "sem url e sem PDF em dados/brutos/conab/pdf/"
            elif bloqueio and "sbicafe.ufv.br" in url:
                motivo = "não tentado: o SBICafé devolveu página de verificação antes"
            else:
                situacao, motivo = baixar_pdf(url, destino)
                if situacao == "faltante" and existe:
                    motivo += "; PDF antigo de outra url mantido em disco, não conferido"
                if situacao == "faltante" and "sbicafe.ufv.br" in url and motivo.startswith("não é PDF"):
                    bloqueio = True
                time.sleep(PAUSA_ENTRE_DOWNLOADS)
        disponivel = situacao != "faltante" and destino.exists() and eh_pdf(destino)
        sha = sha256_arquivo(destino) if disponivel else ""
        tamanho = destino.stat().st_size if sha else ""
        linhas.append({"safra": chave[0], "levantamento": chave[1], "arquivo": arquivo,
                       "url": url, "situacao": situacao, "motivo": motivo, "sha256": sha, "bytes": tamanho})
        print(f"  {chave[0]}/{chave[1]}: {situacao}" + (f" ({motivo})" if motivo else ""))
    return pd.DataFrame(linhas, columns=COLUNAS_MANIFESTO), bloqueio


def nome_xls(safra, levantamento):
    return f"conab_safra{int(safra)}_lev{int(levantamento)}.xls"


def ler_tabelas_xls():
    """Fonte alternativa dos levantamentos sem PDF (montada pelo autor). Ausente = nenhuma."""
    if not config.ARQ_TABELAS_XLS.exists():
        return pd.DataFrame(columns=COLUNAS_TABELAS_XLS)
    t = pd.read_csv(config.ARQ_TABELAS_XLS, dtype={"url": str, "sha256": str})
    faltam = [c for c in COLUNAS_TABELAS_XLS if c not in t.columns]
    if faltam:
        parar(f"{config.ARQ_TABELAS_XLS.name}: faltam as colunas {faltam}")
    if t.duplicated(["safra", "levantamento"]).any():
        parar(f"{config.ARQ_TABELAS_XLS.name}: (safra, levantamento) repetido")
    return t.sort_values(["safra", "levantamento"]).reset_index(drop=True)


def eh_xls(caminho):
    with open(caminho, "rb") as f:
        return f.read(len(ASSINATURA_XLS)) == ASSINATURA_XLS


def obter_xls(tabelas, offline):
    """Baixa (ou confere) os .xls de tabelas_xls.csv. O arquivo só vale se tiver a assinatura OLE2 (d0cf11e0a1b11ae1)
    e o SHA-256 do tabelas_xls.csv; com --offline só se confere o que já está em dados/brutos/conab/xls/."""
    config.PASTA_XLS_CONAB.mkdir(parents=True, exist_ok=True)
    linhas = []
    for _, t in tabelas.iterrows():
        chave = (int(t["safra"]), int(t["levantamento"]))
        arquivo = nome_xls(*chave)
        destino = config.PASTA_XLS_CONAB / arquivo
        esperado = str(t["sha256"]).strip().lower()
        situacao, motivo = "faltante", ""

        def confere():
            return destino.exists() and eh_xls(destino) and sha256_arquivo(destino) == esperado

        if confere():
            situacao = "ja_existia"
        else:
            if destino.exists():
                destino.rename(destino.with_suffix(".invalido"))
                motivo = "arquivo local sem a assinatura ou com SHA-256 diferente do tabelas_xls.csv; renomeado para .invalido"
            if offline:
                motivo = (motivo + "; " if motivo else "") + "ausente em dados/brutos/conab/xls/"
            else:
                situacao, motivo_download = baixar_pdf(t["url"], destino, ASSINATURA_XLS, "XLS")
                motivo = (motivo + "; " if motivo else "") + motivo_download
                if situacao == "baixado" and not confere():
                    destino.rename(destino.with_suffix(".invalido"))
                    situacao, motivo = "faltante", "SHA-256 do arquivo baixado diferente do tabelas_xls.csv"
                time.sleep(PAUSA_ENTRE_DOWNLOADS)
        disponivel = situacao != "faltante" and destino.exists()
        linhas.append({"safra": chave[0], "levantamento": chave[1], "arquivo": arquivo, "url": t["url"],
                       "situacao": situacao, "motivo": motivo,
                       "sha256": sha256_arquivo(destino) if disponivel else "",
                       "bytes": destino.stat().st_size if disponivel else ""})
        print(f"  {chave[0]}/{chave[1]}: {situacao}" + (f" ({motivo})" if motivo else ""))
    return pd.DataFrame(linhas, columns=COLUNAS_MANIFESTO)

def imprimir_faltantes(manifesto, manifesto_xls):
    """Faltantes de PDF; os que têm .xls alternativo disponível aparecem como tal."""
    xls_ok = {(int(r["safra"]), int(r["levantamento"])) for _, r in manifesto_xls.iterrows() if r["sha256"]}
    faltantes = manifesto[manifesto["sha256"] == ""]
    print(f"\nPDFs: {len(manifesto) - len(faltantes)} de {len(manifesto)} disponíveis; {len(faltantes)} faltantes.")
    sem_fonte = []
    for _, f in faltantes.iterrows():
        alternativa = (int(f["safra"]), int(f["levantamento"])) in xls_ok
        if not alternativa:
            sem_fonte.append(f)
        print(f"  FALTANTE {f['safra']}/{f['levantamento']} -> salvar como pdf/{f['arquivo']}: {f['motivo']}"
              + ("  [fonte alternativa: .xls baixado e conferido]" if alternativa else ""))
    print(f"Sem nenhuma fonte (nem PDF nem .xls): {len(sem_fonte)}.")
    return faltantes


def conferir_fontes_da_tabela(tabela, manifesto, manifesto_xls):
    """Cada linha do conab_levantamentos.csv precisa apontar (sha256_pdf) para o arquivo local do seu levantamento."""
    locais = {}
    for m in (manifesto, manifesto_xls):
        for _, r in m.iterrows():
            if r["sha256"]:
                locais[(int(r["safra"]), int(r["levantamento"]))] = r["sha256"]
    problemas = []
    for _, r in tabela.iterrows():
        chave = (int(r["safra"]), int(r["levantamento"]))
        if chave not in locais:
            problemas.append(f"{chave[0]}/{chave[1]}: sem arquivo local (PDF ou .xls)")
        elif str(r["sha256_pdf"]).strip().lower() != locais[chave]:
            problemas.append(f"{chave[0]}/{chave[1]}: sha256_pdf diferente do arquivo local")
    return problemas

# ------------------------------------------------------------------ conab_levantamentos.csv

def validar(offline, manifesto, manifesto_xls):
    if not config.ARQ_CONAB_LEVANTAMENTOS.exists():
        mensagem = f"{config.ARQ_CONAB_LEVANTAMENTOS.name} ainda não existe: depende da conferência do autor (T038)."
        if offline:
            parar(mensagem)
        print(f"\n{mensagem} A validação não foi feita.")
        return
    tabela = pd.read_csv(config.ARQ_CONAB_LEVANTAMENTOS)
    faltam = [c for c in config.COLUNAS_CONAB_LEVANTAMENTOS if c not in tabela.columns]
    if faltam:
        parar(f"{config.ARQ_CONAB_LEVANTAMENTOS.name}: faltam as colunas {faltam}")
    problemas = conferir_fontes_da_tabela(tabela, manifesto, manifesto_xls)
    if problemas:
        parar("linhas do conab_levantamentos.csv sem fonte local conferida: " + "; ".join(problemas))
    validacao = conab_asof.validar_levantamentos(tabela)
    destino = verificar_gravacao(config.TABELAS / "conab_validacao.csv")
    validacao.to_csv(destino, index=False)
    print(f"\nValidação gravada em relatorio/tabelas/{destino.name} ({len(validacao)} linhas).")
    resumo = validacao.groupby(["regra", "resultado"]).size()
    print(resumo.to_string())
    for _, r in validacao[validacao["resultado"] == "relato"].iterrows():
        if r["regra"] in ("levantamento_faltante", "revisao_anterior", "revisao_anterior_arabica"):
            print(f"  relato: {r['regra']} {r['safra']}/{r['levantamento']} valor={r['valor']}")
    nao_conferidas = validacao[(validacao["regra"] == "conferido") & (validacao["resultado"] == "falha")]
    if len(nao_conferidas):
        lista = ", ".join(f"{s}/{l}" for s, l in zip(nao_conferidas["safra"], nao_conferidas["levantamento"]))
        parar(f"linhas com conferido diferente de sim ({lista}); só o autor confere (T038).")
    falhas = validacao[validacao["resultado"] == "falha"]
    if len(falhas):
        parar(f"{len(falhas)} validações com falha; veja {destino.name}.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--extrair", action="store_true", help="grava o rascunho conab_extraido.csv (conferido = não)")
    ap.add_argument("--conferir-automatico", action="store_true",
                    help="conferência automática do rascunho: grava conab_levantamentos.csv (conferido = sim só no que passa)")
    ap.add_argument("--offline", action="store_true", help="não baixa nada; só confere os PDFs presentes")
    args = ap.parse_args()

    boletins = ler_boletins()
    print(f"boletins.csv: {len(boletins)} levantamentos, de {boletins['safra'].min()}/{boletins['levantamento'].iloc[0]} "
          f"a {boletins['safra'].iloc[-1]}/{boletins['levantamento'].iloc[-1]}.")
    print("\nPDFs" + (" (--offline: nada é baixado)" if args.offline else "") + ":")
    manifesto, bloqueio = obter_pdfs(boletins, args.offline)
    tabelas = ler_tabelas_xls()
    print("\nTabelas .xls (fonte alternativa)" + (" (--offline: nada é baixado)" if args.offline else "") + ":")
    manifesto_xls = obter_xls(tabelas, args.offline)
    imprimir_faltantes(manifesto, manifesto_xls)
    if not args.offline:
        for nome, tabela in (("pdf_manifesto.csv", manifesto), ("xls_manifesto.csv", manifesto_xls)):
            destino = verificar_gravacao(config.PASTA_CONAB / nome)
            tabela.to_csv(destino, index=False)
            print(f"Manifesto gravado: {destino.name}")
        if bloqueio:
            parar("o SBICafé devolveu uma página de verificação em vez de PDF; nada foi contornado e as demais linhas dele não foram tentadas. Avise o autor.")

    if args.extrair:
        extrair(boletins, manifesto, manifesto_xls)
        return
    if args.conferir_automatico:
        if conferir_automaticamente(manifesto, manifesto_xls):
            parar("há linhas reprovadas na conferência automática (listadas acima); nada foi marcado como sim nelas.")
    validar(args.offline, manifesto, manifesto_xls)

def extrair(boletins, manifesto, manifesto_xls):
    """Rascunho conab_extraido.csv: sempre conferido = não; célula sem leitura segura fica vazia (nunca se preenche).
    PDFs com pdfplumber; os levantamentos sem PDF (tabelas_xls.csv) com xlrd. Os problemas de cada levantamento vão para
    conab_extracao_problemas.csv, que a conferência automática usa no relatório."""
    import pdfplumber
    import conab_extracao

    pdfs = {(int(r["safra"]), int(r["levantamento"])): r for _, r in manifesto.iterrows() if r["sha256"]}
    xls = {(int(r["safra"]), int(r["levantamento"])): r for _, r in manifesto_xls.iterrows() if r["sha256"]}
    linhas, relatorio, fora, problemas_csv = [], [], [], []
    print("\nExtração (pdfplumber para PDF, xlrd para .xls):")
    for _, b in boletins.iterrows():
        chave = (int(b["safra"]), int(b["levantamento"]))
        base = {"safra": chave[0], "levantamento": chave[1], "data_divulgacao": b["data_divulgacao"],
                "data_aproximada": b["data_aproximada"], "conferido": "não"}
        if chave in pdfs:
            origem, tipo = pdfs[chave], "pdf"
            try:
                with pdfplumber.open(config.PASTA_PDF_CONAB / origem["arquivo"]) as pdf:
                    textos = []
                    for pagina in pdf.pages:
                        textos.append(pagina.extract_text() or "")
                        pagina.flush_cache()
                achados, problemas = conab_extracao.extrair_do_texto(textos)
                achados, problemas = conab_extracao.aplicar_leituras_de_texto(chave, achados, problemas, textos)
            except Exception as erro:
                achados, problemas = {}, [f"falha ao ler o PDF ({type(erro).__name__})"]
        elif chave in xls:
            origem, tipo = xls[chave], "xls"
            try:
                achados, problemas = conab_extracao.extrair_do_xls(config.PASTA_XLS_CONAB / origem["arquivo"])
            except Exception as erro:
                achados, problemas = {}, [f"falha ao ler o .xls ({type(erro).__name__})"]
        else:
            fora.append(chave)
            print(f"  {chave[0]}/{chave[1]}: sem PDF e sem .xls; fica fora do rascunho")
            continue
        linha = conab_extracao.linha_do_rascunho(achados)
        linhas.append({**base, **linha, "url": origem["url"], "sha256_pdf": origem["sha256"]})
        vazias = [c for c in config.COLUNAS_PRODUCAO_CONAB if linha[c] is None]
        regras = sorted({a["regra"] for a in achados.values() if "faixa" in a["regra"] or "excedentes" in a["regra"]})
        relatorio.append((chave, tipo, vazias, problemas, regras))
        problemas_csv += [{"safra": chave[0], "levantamento": chave[1], "origem": tipo, "problema": p} for p in problemas]
        print(f"  {chave[0]}/{chave[1]} [{tipo}]: {len(config.COLUNAS_PRODUCAO_CONAB) - len(vazias)} de "
              f"{len(config.COLUNAS_PRODUCAO_CONAB)} células lidas" + (f"; regra: {', '.join(regras)}" if regras else ""))
    rascunho = pd.DataFrame(linhas)
    for coluna in config.COLUNAS_CONAB_LEVANTAMENTOS:
        if coluna not in rascunho.columns:
            rascunho[coluna] = ""
    rascunho = rascunho[config.COLUNAS_CONAB_LEVANTAMENTOS]
    destino = verificar_gravacao(config.ARQ_CONAB_EXTRAIDO)
    rascunho.to_csv(destino, index=False)
    destino_problemas = verificar_gravacao(config.PASTA_CONAB / "conab_extracao_problemas.csv")
    pd.DataFrame(problemas_csv, columns=["safra", "levantamento", "origem", "problema"]).to_csv(destino_problemas, index=False)

    print(f"\nRascunho gravado em dados/brutos/conab/{destino.name}: {len(rascunho)} linhas, todas com conferido = não.")
    print(f"Fora do rascunho (sem nenhuma fonte): {', '.join(f'{s}/{l}' for s, l in fora) or 'nenhum'}.")
    completas = [r for r in relatorio if not r[2]]
    print(f"Levantamentos com as 10 células lidas: {len(completas)}; com células vazias: {len(relatorio) - len(completas)}.")
    print("\nCélulas vazias e problemas por levantamento (as 4 obrigatórias são prod_total e prod_arabica, atual e anterior):")
    for chave, tipo, vazias, problemas, _ in relatorio:
        if vazias or problemas:
            print(f"  {chave[0]}/{chave[1]} [{tipo}] vazias: {', '.join(vazias) if vazias else 'nenhuma'}")
            for problema in problemas:
                print(f"      - {problema}")
    print("\nNada foi conferido ainda: todo valor acima é leitura automática (use --conferir-automatico).")


def conferir_automaticamente(manifesto, manifesto_xls):
    """Conferência automática (decisão do autor em 2026-12-11): marca conferido = sim nas linhas que passam em
    `conab_extracao.conferencia_automatica` e grava conab_levantamentos.csv. Linha reprovada fica com conferido = não e é listada."""
    import conab_extracao

    if not config.ARQ_CONAB_EXTRAIDO.exists():
        parar("conab_extraido.csv não existe; rode antes `python src/17_conab_levantamentos.py --extrair`.")
    rascunho = pd.read_csv(config.ARQ_CONAB_EXTRAIDO, dtype={"pagina": str, "sha256_pdf": str, "url": str})
    conf = conab_extracao.conferencia_automatica(rascunho)
    reprovadas = set(map(tuple, conf[conf["resultado"] == "falha"][["safra", "levantamento"]].drop_duplicates().to_numpy()))
    final = rascunho.copy()
    final["conferido"] = ["não" if (int(s), int(l)) in reprovadas else "sim"
                          for s, l in zip(final["safra"], final["levantamento"])]
    destino_conf = verificar_gravacao(config.TABELAS / "conab_conferencia_automatica.csv")
    conf.to_csv(destino_conf, index=False)
    print(f"\nConferência automática gravada em relatorio/tabelas/{destino_conf.name} ({len(conf)} verificações).")
    print(conf.groupby(["regra", "resultado"]).size().to_string())

    destino = config.ARQ_CONAB_LEVANTAMENTOS
    if destino.exists():
        antigo = pd.read_csv(destino, dtype=str).fillna("")
        novo = final.astype(str).replace({"nan": ""})
        if not antigo.equals(novo.reset_index(drop=True)[antigo.columns]):
            parar(f"{destino.name} já existe e difere do resultado desta conferência; ele não é sobrescrito.")
    else:
        final.to_csv(verificar_gravacao(destino), index=False)
    print(f"{destino.name}: {len(final)} linhas, {int((final['conferido'] == 'sim').sum())} com conferido = sim "
          f"e {len(reprovadas)} reprovadas.")

    problemas = pd.read_csv(config.PASTA_CONAB / "conab_extracao_problemas.csv") \
        if (config.PASTA_CONAB / "conab_extracao_problemas.csv").exists() else pd.DataFrame(columns=["safra", "levantamento", "problema"])
    ver = sorted(reprovadas)
    if ver:
        print("\nLinhas reprovadas ou com célula obrigatória vazia:")
    for safra, lev in ver:
        linha = rascunho[(rascunho["safra"] == safra) & (rascunho["levantamento"] == lev)].iloc[0]
        print(f"  {safra}/{lev}  páginas lidas: {linha['pagina'] or 'nenhuma'}")
        for _, f in conf[(conf["safra"] == safra) & (conf["levantamento"] == lev) & (conf["resultado"] == "falha")].iterrows():
            print(f"      FALHA {f['regra']}: {f['detalhe']}")
        for p in problemas[(problemas["safra"] == safra) & (problemas["levantamento"] == lev)]["problema"]:
            print(f"      leitura: {p}")
    return len(reprovadas)

if __name__ == "__main__":
    main()
