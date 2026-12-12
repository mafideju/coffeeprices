"""Blocos de variáveis da Fase D e a regra de decisão pré-registrada (seção 3.3 de docs/preregistro-faseD.md).

`decidir` é pura: só recebe as notas agrupadas de CV (macro-F1) do RF de classificação de cada variante, na
configuração escolhida depois do desempate. A logística, a regressão e o teste não decidem e não têm parâmetro aqui.
"""
import math

import config

VARIANTES = list(config.VARIANTES_BLOCOS)           # R, R+C, R+B, R+C+B
BLOCOS_DA_VARIANTE = {"R": [], "R+C": ["C"], "R+B": ["B"], "R+C+B": ["C", "B"]}


def variaveis_da_variante(variante):
    return list(config.VARIANTES_BLOCOS[variante])


def _supera(maior, menor, tolerancia):
    """Diferença estritamente maior que a tolerância (exatamente 0,03 não conta); arredonda ruído de ponto flutuante."""
    return round(maior - menor, 9) > round(tolerancia, 9)


def decidir(notas, tolerancia=config.TOLERANCIA_BLOCOS):
    """Regra 3.3. `notas`: {"R": x, "R+C": x, "R+B": x, "R+C+B": x} (macro-F1 agrupado do RF na CV).

    Devolve {"variante", "blocos", "motivo"}.
    """
    faltam = [v for v in VARIANTES if v not in notas]
    if faltam:
        raise ValueError(f"faltam as notas das variantes {faltam}")
    if any(not isinstance(notas[v], (int, float)) or math.isnan(notas[v]) for v in VARIANTES):
        raise ValueError("todas as notas precisam ser números")
    r, c, b, cb = notas["R"], notas["R+C"], notas["R+B"], notas["R+C+B"]
    passa_c, passa_b = _supera(c, r, tolerancia), _supera(b, r, tolerancia)

    def resultado(variante, motivo):
        return {"variante": variante, "blocos": list(BLOCOS_DA_VARIANTE[variante]), "motivo": motivo}

    if not passa_c and not passa_b:
        return resultado("R", f"nenhum bloco superou R em mais de {tolerancia:g} (R+C {c - r:+.4f}, R+B {b - r:+.4f}); "
                              "dentro da tolerância fica a versão mais simples")
    if passa_c and not passa_b:
        return resultado("R+C", f"só o bloco C superou R em mais de {tolerancia:g} (R+C {c - r:+.4f}; R+B {b - r:+.4f})")
    if passa_b and not passa_c:
        return resultado("R+B", f"só o bloco B superou R em mais de {tolerancia:g} (R+B {b - r:+.4f}; R+C {c - r:+.4f})")

    melhor_isolado = max(c, b)
    if _supera(cb, melhor_isolado, tolerancia):
        return resultado("R+C+B", f"os dois blocos passaram e R+C+B superou o melhor bloco isolado em "
                                  f"{cb - melhor_isolado:+.4f}, mais de {tolerancia:g}")
    if _supera(b, c, tolerancia):
        return resultado("R+B", f"os dois blocos passaram, R+C+B não superou o melhor isolado em mais de {tolerancia:g} "
                                f"({cb - melhor_isolado:+.4f}) e R+B ficou acima de R+C em {b - c:+.4f}, mais de {tolerancia:g}")
    return resultado("R+C", f"os dois blocos passaram, R+C+B não superou o melhor isolado em mais de {tolerancia:g} "
                            f"({cb - melhor_isolado:+.4f}) e a diferença entre R+C e R+B ({c - b:+.4f}) é de até {tolerancia:g}: "
                            "fica R+C, porque H1 e H5 têm base mais forte que H8")


def texto_da_decisao(notas, decisao, tolerancia=config.TOLERANCIA_BLOCOS):
    """Texto de relatorio/tabelas/decisao_blocos_faseD.txt: notas, aplicação da regra e decisão."""
    r = notas["R"]
    linhas = [
        "Decisão dos blocos C (Conab) e B (clima da Bahia), regra da seção 3.3 do pré-registro (docs/preregistro-faseD.md).",
        "Métrica de decisão: nota agrupada de CV (macro-F1) do RF de classificação, na configuração escolhida depois do desempate.",
        "A logística, a regressão e o teste são relatados e não decidem.",
        "",
        "Notas (macro-F1 agrupado da CV, RF de classificação):",
    ]
    for v in VARIANTES:
        extra = "" if v == "R" else f"  (diferença para R: {notas[v] - r:+.4f}; supera R em mais de {tolerancia:g}: " \
                                    f"{'sim' if _supera(notas[v], r, tolerancia) else 'não'})"
        linhas.append(f"  {v:6s} {notas[v]:.4f}{extra}")
    linhas += [
        "",
        f"Tolerância: {tolerancia:g}; diferença exatamente igual à tolerância não conta como superar.",
        f"Decisão: {decisao['variante']} (blocos que entram: {', '.join(decisao['blocos']) or 'nenhum'}).",
        f"Motivo: {decisao['motivo']}.",
        "",
        "Leitura: a escolha da variante com robusta (R) é posterior ao teste, e a validação cruzada quase não "
        "confirmou o ganho. Ver a seção 3.5: todo resultado é relatado, inclusive \"nenhum bloco entrou\".",
    ]
    return "\n".join(linhas) + "\n"
