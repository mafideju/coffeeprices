"""Fase D: leitura das tabelas "Comparativo de área em produção, produtividade e produção" dos boletins da Conab
(texto dos PDFs, já extraído com pdfplumber, e planilhas .xls) e a conferência automática do rascunho.

Funções puras, testáveis sem PDF. Regras (decididas pelo autor em 2026-12-11):
  - linha com 9 números: produção anterior = 7º, atual = 8º (o 9º é a variação, usada como conferência de alinhamento);
  - boletim com faixa (inferior/superior) para a safra atual: atual = (inferior + superior) / 2, e a produção anterior é a
    coluna que vem antes da faixa; a faixa só vale se as duas variações impressas baterem com os valores lidos;
  - dígitos separados por espaço no texto do PDF ("2 3,29", "( 0,2)", "1 ,6") são reagrupados;
  - nada é preenchido por suposição: o que não passa nas conferências fica vazio e entra na lista de problemas.
"""
import re
import unicodedata

import pandas as pd

NUMEROS_POR_LINHA = 9          # área (3), produtividade (3), produção (3): anterior, atual, variação
POS_PROD_ANTERIOR = 6
POS_PROD_ATUAL = 7
POS_PROD_VARIACAO = 8
ESPECIES = ("total", "arabica", "conilon")
LINHAS_ALVO = {"total": ("BRASIL", "BA"), "arabica": ("BRASIL", "BA"), "conilon": ("BRASIL",)}
TOLERANCIA_VARIACAO = 0.2      # pontos percentuais; as variações impressas têm uma casa decimal
OBRIGATORIAS = ["prod_total", "prod_total_anterior", "prod_arabica", "prod_arabica_anterior"]

_NUMERO = re.compile(r"^\(?\d{1,3}(?:\.\d{3})*(?:,\d+)?\)?$|^\(?\d+(?:,\d+)?\)?$")
_TRACO = {"-", "–", "—"}
_TITULO_PRODUCAO = "comparativo de area em producao"
_INICIO_DE_TITULO = re.compile(r"^(tabela|quadro)\s*\d")


def normalizar(texto):
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", sem_acento.casefold()).strip()


def juntar_digitos_separados(linha):
    """'( 0,2)' -> '(0,2)'; '1 ,6' -> '1,6'; '2 3,29' -> '23,29'. Todo número do boletim tem vírgula, então um dígito
    solto antes de um número com vírgula é sempre a primeira parte dele."""
    linha = re.sub(r"\(\s+", "(", linha)
    linha = re.sub(r"(\d)\s+,(\d)", r"\1,\2", linha)
    return re.sub(r"(?<!\S)(\d)\s+(\d{1,3},\d)", r"\1\2", linha)


def classificar_especie(titulo, linha_seguinte=""):
    """'total', 'arabica' ou 'conilon' a partir do título (e da linha seguinte, se for um complemento entre parênteses)."""
    t = normalizar(titulo)
    if linha_seguinte.strip().startswith("("):
        t = t + " " + normalizar(linha_seguinte)
    if "cafe total" in t or "total de cafe" in t or "cafe (arabica e conilon)" in t:
        return "total"
    if "conilon" in t and "arabica" not in t:
        return "conilon"
    if "arabica" in t and "conilon" not in t:
        return "arabica"
    if "conilon" in t:
        return "conilon"
    return None


def numero(token):
    """'1.863.125,8' -> 1863125.8; '(0,7)' -> -0.7; traço -> None."""
    if token in _TRACO or not _NUMERO.match(token):
        return None
    negativo = token.startswith("(")
    valor = float(token.strip("()").replace(".", "").replace(",", "."))
    return -valor if negativo else valor


def _rotulo_misturado(partes):
    """Número de tokens do rótulo quando 'BRASIL' veio sobreposto ao rodapé 'Fonte: Conab' (ex.: 'FoBnRtAe:S ICLonab');
    0 se não for esse caso. Só vale se as letras de BRASIL aparecem em ordem e o resto é do rodapé."""
    k = next((i for i, t in enumerate(partes) if _NUMERO.match(t)), None)
    if k is None or not 1 <= k <= 3:
        return 0
    pre = "".join(partes[:k])
    resto, alvo = [], iter("BRASIL")
    esperado = next(alvo, None)
    for ch in pre:
        if esperado is not None and ch == esperado:
            esperado = next(alvo, None)
        else:
            resto.append(ch.lower())
    if esperado is not None or any(ch not in "fonte:conab" for ch in resto):
        return 0
    return k


def numeros_da_linha(linha, rotulo):
    """Os tokens depois do rótulo, quando a linha começa com ele; None se não começa. Devolve (tokens, todos_numericos)."""
    partes = juntar_digitos_separados(linha).split()
    if partes and partes[0] != rotulo and rotulo == "BRASIL":
        k = _rotulo_misturado(partes)
        if k:
            partes = ["BRASIL"] + partes[k:]
    if not partes or partes[0] != rotulo:
        return None
    resto = partes[1:]
    return resto, all(t in _TRACO or _NUMERO.match(t) for t in resto)


def _variacao_confere(variacao, base, novo):
    """A variação impressa (None = traço = 0) bate com (novo/base - 1) * 100 dentro da tolerância."""
    if base is None or novo is None or base == 0:
        return False
    return abs((0.0 if variacao is None else variacao) - (novo / base - 1) * 100) <= TOLERANCIA_VARIACAO


def ler_producao(valores):
    """valores: números da linha (None = traço). Devolve (leitura, motivo); leitura = {anterior, atual, regra, aviso}."""
    n = len(valores)
    if n == NUMEROS_POR_LINHA:
        e, f, v = valores[POS_PROD_ANTERIOR], valores[POS_PROD_ATUAL], valores[POS_PROD_VARIACAO]
        if e is None or f is None:
            return None, "produção ilegível (traço no lugar do valor)"
        aviso = "" if _variacao_confere(v, e, f) else "variação impressa não bate com os valores lidos"
        return {"anterior": e, "atual": f, "regra": "9 colunas", "aviso": aviso}, ""
    if n > NUMEROS_POR_LINHA:
        e, f, v = valores[POS_PROD_ANTERIOR], valores[POS_PROD_ATUAL], valores[POS_PROD_VARIACAO]
        if e is not None and f is not None and _variacao_confere(v, e, f):
            return {"anterior": e, "atual": f, "regra": "9 colunas (colunas excedentes ignoradas)", "aviso": ""}, ""
    if n >= 5:
        e, inf, sup, v_inf, v_sup = valores[-5:]
        if None not in (e, inf, sup) and _variacao_confere(v_inf, e, inf) and _variacao_confere(v_sup, e, sup):
            if sup < inf:
                return None, "faixa com superior menor que inferior"
            return {"anterior": e, "atual": (inf + sup) / 2, "regra": "faixa (ponto médio)", "aviso": ""}, ""
    return None, f"{n} colunas, sem leitura segura (esperado 9, ou faixa inferior/superior com variações que batam)"


def extrair_do_texto(paginas):
    """paginas: lista de textos (índice 0 = página 1). Devolve (achados, problemas).

    achados[(especie, rotulo)] = {"pagina", "anterior", "atual", "regra", "aviso"} só para linhas lidas com segurança.
    problemas: lista de textos (tabela ausente, linha ausente, linha sem leitura segura).
    """
    achados, vistos, problemas = {}, set(), []
    atual = None
    for numero_pagina, texto in enumerate(paginas, start=1):
        linhas = (texto or "").splitlines()
        for i, linha in enumerate(linhas):
            n = normalizar(linha)
            seguinte = linhas[i + 1] if i + 1 < len(linhas) else ""
            # o título pode quebrar em duas linhas ("... Comparativo de área em" / "produção, produtividade e produção")
            if "comparativo de" in n and _TITULO_PRODUCAO in n + " " + normalizar(seguinte):
                anterior = linhas[i - 1] if i > 0 and not _INICIO_DE_TITULO.match(n) \
                    and _INICIO_DE_TITULO.match(normalizar(linhas[i - 1])) else ""
                atual = classificar_especie(anterior + " " + linha, seguinte)
                if atual is None:
                    problemas.append(f"p{numero_pagina}: título de tabela de produção sem espécie reconhecida: {linha.strip()[:70]}")
                continue
            if _INICIO_DE_TITULO.match(n):
                atual = None
                continue
            if atual is None:
                continue
            for rotulo in LINHAS_ALVO[atual]:
                lida = numeros_da_linha(linha, rotulo)
                if lida is None or (atual, rotulo) in vistos:
                    continue
                vistos.add((atual, rotulo))
                tokens, numericos = lida
                if not numericos:
                    problemas.append(f"p{numero_pagina}: linha {rotulo} da tabela {atual} com texto no meio dos números: "
                                     f"{' '.join(tokens)[:170]}")
                    continue
                leitura, motivo = ler_producao([numero(t) for t in tokens])
                if leitura is None:
                    problemas.append(f"p{numero_pagina}: linha {rotulo} da tabela {atual}: {motivo}: {' '.join(tokens)[:170]}")
                else:
                    achados[(atual, rotulo)] = {"pagina": numero_pagina, **leitura}
                    if leitura["aviso"]:
                        problemas.append(f"p{numero_pagina}: linha {rotulo} da tabela {atual} lida, mas {leitura['aviso']}")
    for especie in ESPECIES:
        for rotulo in LINHAS_ALVO[especie]:
            if (especie, rotulo) not in achados and not any(f"linha {rotulo} da tabela {especie}" in p for p in problemas):
                problemas.append(f"linha {rotulo} da tabela {especie} não encontrada")
    return achados, problemas


def extrair_do_xls(caminho):
    """Mesma saída de `extrair_do_texto`, lendo as abas '1 Café Total', '2 Café Arábica' e '3 Café Conilon' da tabela de
    dados oficial da Conab. A produção da safra atual vem como faixa (colunas 'Inferior' e 'Superior' depois de '(e)')."""
    import xlrd

    livro = xlrd.open_workbook(str(caminho))
    achados, problemas = {}, []
    abas = {}
    for aba in livro.sheets():
        achado = re.match(r"^[123] cafe (total|arabica|conilon)$", normalizar(aba.name))
        if achado:
            abas[achado.group(1)] = aba
    for especie in ESPECIES:
        aba = abas.get(especie)
        if aba is None:
            problemas.append(f"aba da tabela {especie} não encontrada")
            continue
        coluna_e = next((c for r in range(min(aba.nrows, 10)) for c in range(aba.ncols)
                         if "(e)" in str(aba.cell_value(r, c))), None)
        if coluna_e is None or coluna_e + 4 >= aba.ncols:
            problemas.append(f"aba {aba.name}: coluna de produção '(e)' não encontrada")
            continue
        for rotulo in LINHAS_ALVO[especie]:
            linha = next((r for r in range(aba.nrows) if str(aba.cell_value(r, 0)).strip() == rotulo), None)
            if linha is None:
                problemas.append(f"aba {aba.name}: linha {rotulo} não encontrada")
                continue
            e, inf, sup, v_inf, v_sup = (aba.cell_value(linha, coluna_e + k) for k in range(5))
            if not all(isinstance(x, float) for x in (e, inf, sup, v_inf, v_sup)):
                problemas.append(f"aba {aba.name}: linha {rotulo} com célula de produção vazia ou de texto")
            elif sup < inf:
                # desde 2022 a Conab publica valor único: a coluna "inferior" traz o valor e "superior" repete o anterior
                if sup == e and _variacao_confere(v_inf, e, inf):
                    achados[(especie, rotulo)] = {"pagina": aba.name, "anterior": e, "atual": inf,
                                                  "regra": "valor único (coluna inferior)", "aviso": ""}
                else:
                    problemas.append(f"aba {aba.name}: linha {rotulo} com superior ({sup:g}) menor que inferior ({inf:g}); "
                                     "a planilha não traz uma faixa válida")
            elif not (_variacao_confere(v_inf, e, inf) and _variacao_confere(v_sup, e, sup)):
                problemas.append(f"aba {aba.name}: linha {rotulo} com variações impressas que não batem com os valores")
            else:
                regra = "ponto único (inferior = superior)" if sup == inf else "faixa (ponto médio)"
                achados[(especie, rotulo)] = {"pagina": aba.name, "anterior": e, "atual": (inf + sup) / 2,
                                              "regra": regra, "aviso": ""}
    return achados, problemas


# Decisão do autor (2026-12-11): a planilha da Conab de 2021/3 e 2021/4 traz o arábica da safra 2020 com 48737,2 contra 48767,1
# nos boletins 2020/4 e 2021/1; a soma do anterior fica -29,9 fora e é aceita só nessas duas linhas.
SOMA_ANTERIOR_ACEITA = {(2021, 3): -29.9, (2021, 4): -29.9}

# Boletins cuja tabela só traz o café total: arábica e conilon do BRASIL saem do texto (resumo executivo e avaliação por
# espécie). A safra anterior de cada espécie não está no texto e fica vazia. `formato` é o número como impresso.
LEITURAS_DE_TEXTO = {
    (2021, 2): {("arabica", "BRASIL"): (33364.8, "33.364,8", (10,)), ("conilon", "BRASIL"): (15442.2, "15.442,2", (10,))},
    (2022, 2): {("arabica", "BRASIL"): (35711.9, "35.711,9", (10, 28)), ("conilon", "BRASIL"): (17716.4, "17.716,4", (10, 29))},
}


def aplicar_leituras_de_texto(chave, achados, problemas, paginas):
    """Completa `achados` com LEITURAS_DE_TEXTO[chave], só se o número impresso aparecer em todas as páginas citadas."""
    for (especie, rotulo), (valor, formato, pags) in LEITURAS_DE_TEXTO.get(chave, {}).items():
        if (especie, rotulo) in achados:
            continue
        faltam = [p for p in pags if p > len(paginas) or formato not in (paginas[p - 1] or "")]
        if faltam:
            problemas.append(f"leitura de texto {especie}-{rotulo}: {formato} não aparece na(s) página(s) {faltam}")
            continue
        achados[(especie, rotulo)] = {"pagina": ",".join(f"p{p}" for p in pags), "anterior": None, "atual": valor,
                                      "regra": "texto do boletim", "aviso": ""}
        problemas[:] = [p for p in problemas if f"linha {rotulo} da tabela {especie}" not in p]
    return achados, problemas


def linha_do_rascunho(achados):
    """Colunas de produção do rascunho (config.COLUNAS_PRODUCAO_CONAB) e a coluna `pagina`. Célula sem achado fica None."""
    campos = {
        "prod_total": ("total", "BRASIL"), "prod_arabica": ("arabica", "BRASIL"), "prod_conilon": ("conilon", "BRASIL"),
        "prod_ba_total": ("total", "BA"), "prod_ba_arabica": ("arabica", "BA"),
    }
    saida, paginas = {}, []
    for coluna, chave in campos.items():
        a = achados.get(chave)
        saida[coluna] = None if a is None else a["atual"]
        saida[coluna + "_anterior"] = None if a is None else a["anterior"]
        if a is not None:
            paginas.append(f"{chave[0]}-{chave[1]}:{a['pagina']}")
    saida["pagina"] = ";".join(paginas)
    return saida


def conferencia_automatica(tabela, tolerancia=1.0):
    """Conferência automática do rascunho (decisão do autor em 2026-12-11, no lugar da conferência linha a linha).

    Por linha: (1) as 4 colunas obrigatórias preenchidas; (2) arábica + conilon = total (±tolerância) quando há conilon, na
    safra atual e na anterior; (3) produção anterior (total e arábica) = produção do último levantamento da safra anterior
    (±tolerância); sem esse levantamento na tabela a regra é 'sem_referencia' e não reprova. Devolve um DataFrame com uma
    linha por (levantamento, regra): resultado em {'ok', 'falha', 'sem_referencia'} e o detalhe com os números.
    """
    t = tabela.copy()
    for c in OBRIGATORIAS + ["prod_conilon", "prod_conilon_anterior"]:
        t[c] = pd.to_numeric(t[c], errors="coerce")
    ultimo = t.sort_values(["safra", "levantamento"]).groupby("safra").tail(1).set_index("safra")
    saida = []

    def registrar(r, regra, resultado, detalhe):
        saida.append({"safra": int(r["safra"]), "levantamento": int(r["levantamento"]), "regra": regra,
                      "resultado": resultado, "detalhe": detalhe})

    for _, r in t.iterrows():
        chave = (int(r["safra"]), int(r["levantamento"]))
        dispensadas = {"prod_arabica_anterior"} if chave in LEITURAS_DE_TEXTO else set()
        vazias = [c for c in OBRIGATORIAS if pd.isna(r[c]) and c not in dispensadas]
        registrar(r, "obrigatorias", "falha" if vazias else "ok",
                  f"vazias: {', '.join(vazias)}" if vazias else "as 4 colunas preenchidas")
        for sufixo, rotulo in (("", "atual"), ("_anterior", "anterior")):
            total, arabica, conilon = r["prod_total" + sufixo], r["prod_arabica" + sufixo], r["prod_conilon" + sufixo]
            if pd.isna(conilon) or pd.isna(total) or pd.isna(arabica):
                registrar(r, f"soma_{rotulo}", "sem_referencia", "sem conilon ou sem arábica/total para somar")
                continue
            dif = arabica + conilon - total
            aceita = rotulo == "anterior" and (int(r["safra"]), int(r["levantamento"])) in SOMA_ANTERIOR_ACEITA \
                and abs(dif - SOMA_ANTERIOR_ACEITA[(int(r["safra"]), int(r["levantamento"]))]) <= 0.05
            registrar(r, f"soma_{rotulo}", "ok" if abs(dif) <= tolerancia else ("aceita" if aceita else "falha"),
                      f"arábica {arabica:g} + conilon {conilon:g} - total {total:g} = {dif:.2f}")
        safra_ref = int(r["safra"]) - 1
        for col in ("prod_total", "prod_arabica"):
            valor = r[col + "_anterior"]
            sem_ref = safra_ref not in ultimo.index or pd.isna(ultimo.loc[safra_ref, col])
            if sem_ref or pd.isna(valor):
                registrar(r, f"anterior_{col}", "sem_referencia",
                          f"sem {col} do último levantamento da safra {safra_ref}" if sem_ref else "anterior vazio")
                continue
            ref = ultimo.loc[safra_ref, col]
            dif = valor - ref
            registrar(r, f"anterior_{col}", "ok" if abs(dif) <= tolerancia else "revisao",
                      f"anterior {valor:g} - último levantamento da safra {safra_ref} "
                      f"({int(ultimo.loc[safra_ref, 'levantamento'])}) {ref:g} = {dif:.2f}")
    return pd.DataFrame(saida, columns=["safra", "levantamento", "regra", "resultado", "detalhe"])
