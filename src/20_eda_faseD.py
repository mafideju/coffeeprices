"""Fase D, script 20: análise exploratória (Conab, clima da Bahia e correlações dos blocos).

`--so-clima`: só as saídas que usam o clima da Bahia (validacao_power_inmet.csv e as figuras 22 e 23), sem Conab e sem alvo.
Sem a opção: também as tabelas e figuras da Conab (descritivas, usam o alvo de todo o período e não decidem nada) e a
correlacao_blocos_alvo_treino.csv (só treino). Só grava nomes novos da Fase D. Saídas determinísticas (sem data nas figuras).
"""
import argparse
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import clima_bahia
import conab_asof
import config

NOTA_NAO_INDEPENDENTE = "leitura não independente: usa o alvo de todo o período, inclusive o teste; não decide nada"
NOTA_INDICATIVA = "resultado indicativo: poucas safras e poucos ciclos de bienalidade"
ARQ_CLIMA_BAHIA = config.DADOS_BRUTOS / "clima_pontos_bahia.csv"
ARQ_INMET_MENSAL = config.DADOS_BRUTOS / "inmet_mensal.csv"
NOMES_PERMITIDOS = {"conab_producao_por_safra.csv", "conab_alternancia_arabica.csv", "validacao_power_inmet.csv",
                    "correlacao_blocos_alvo_treino.csv", "20_conab_producao_bienalidade.png", "21_conab_vs_alvo.png",
                    "22_validacao_power_inmet.png", "23_chuva_bahia_anomalias.png"}


def parar(mensagem):
    print(f"ERRO: {mensagem}")
    sys.exit(1)


def destino(pasta, nome):
    if nome not in NOMES_PERMITIDOS:
        parar(f"tentativa de gravar {nome}, que não é uma saída do script 20")
    return pasta / nome


def salvar_figura(figura, nome):
    figura.tight_layout()
    figura.savefig(destino(config.FIGURAS, nome), dpi=150)
    plt.close(figura)
    print(f"  figura {nome}")


def gravar_tabela(tabela, nome):
    tabela.to_csv(destino(config.TABELAS, nome), index=False, lineterminator="\n")
    print(f"  tabela {nome} ({len(tabela)} linhas)")


# ------------------------------------------------------------------ clima da Bahia (T065)

def clima():
    power = pd.read_csv(ARQ_CLIMA_BAHIA, parse_dates=["mes"])
    inmet = pd.read_csv(ARQ_INMET_MENSAL, parse_dates=["mes"])
    validacao = clima_bahia.validar_power_inmet(power, inmet)
    print("\nValidação NASA POWER contra INMET:")
    print(validacao.round(4).to_string(index=False))
    gravar_tabela(validacao.round(6), "validacao_power_inmet.csv")

    figura, eixos = plt.subplots(1, 2, figsize=(12, 4.5))
    for eixo, (estacao, ponto) in zip(eixos, [("A433", "BRUMADO"), ("A430", "PIATA")]):
        a = power[power["ponto"] == ponto].set_index("mes")["chuva_mm_dia"].dropna()
        i = inmet[(inmet["estacao"] == estacao) & inmet["mes_valido"]].set_index("mes")["chuva_mm_dia"].dropna()
        comum = a.index.intersection(i.index).sort_values()
        eixo.scatter(i.loc[comum], a.loc[comum], s=14, alpha=0.7)
        limite = float(max(a.loc[comum].max(), i.loc[comum].max())) * 1.05
        eixo.plot([0, limite], [0, limite], color="gray", linestyle="--", linewidth=1)
        linha = validacao[validacao["estacao"] == estacao].iloc[0]
        eixo.set_title(f"{ponto} (NASA POWER) × {estacao} (INMET)\n{int(linha['meses_em_comum'])} meses "
                       f"({linha['primeiro_mes_comum']} a {linha['ultimo_mes_comum']}), r = {linha['corr_chuva']:.2f}")
        eixo.set_xlabel("INMET, chuva (mm/dia)")
        eixo.set_ylabel("NASA POWER, chuva (mm/dia)")
    figura.suptitle("Validação da chuva mensal: NASA POWER contra INMET (só meses válidos nas duas fontes)")
    salvar_figura(figura, "22_validacao_power_inmet.png")

    figura, eixo = plt.subplots(figsize=(12, 4.5))
    for ponto in config.PONTOS_ALERTA_CHUVA:
        serie = clima_bahia.anomalia_mensal(
            power[power["ponto"] == ponto].set_index("mes")["chuva_mm_dia"].sort_index(), config.ANO_CLIMATOLOGIA_FIM)
        eixo.plot(serie.index, serie.to_numpy(), label=ponto, linewidth=1.2)
    eixo.axhline(0, color="gray", linewidth=0.8)
    eixo.set_title(f"Anomalia mensal de chuva (mm/dia) contra a média de {config.ANO_CLIMATOLOGIA_INICIO} a "
                   f"{config.ANO_CLIMATOLOGIA_FIM}, de {power['mes'].min():%Y-%m} a {power['mes'].max():%Y-%m}")
    eixo.set_ylabel("anomalia (mm/dia)")
    eixo.legend()
    salvar_figura(figura, "23_chuva_bahia_anomalias.png")


# ------------------------------------------------------------------ Conab (T064)

def ultimos_por_safra(levantamentos):
    return levantamentos.sort_values(["safra", "levantamento"]).groupby("safra").tail(1).reset_index(drop=True)


def conab(dataset):
    levantamentos = pd.read_csv(config.ARQ_CONAB_LEVANTAMENTOS)
    if not (levantamentos["conferido"].astype(str).str.lower() == "sim").all():
        parar("há levantamento com conferido diferente de sim")
    ultimo = ultimos_por_safra(levantamentos)
    por_safra = ultimo[["safra", "levantamento", "data_divulgacao", "prod_total", "prod_arabica", "prod_conilon",
                        "prod_ba_total", "prod_ba_arabica"]].copy()
    por_safra["var_total_pct"] = (por_safra["prod_total"].pct_change() * 100).where(
        por_safra["safra"].diff() == 1)
    gravar_tabela(por_safra.round(6), "conab_producao_por_safra.csv")

    alternancia = por_safra[["safra", "prod_arabica"]].copy()
    alternancia["var_arabica_pct"] = (alternancia["prod_arabica"].pct_change() * 100).where(alternancia["safra"].diff() == 1)
    alternancia["sinal"] = np.sign(alternancia["var_arabica_pct"])
    trocas = conab_asof.trocas_de_sinal(alternancia["var_arabica_pct"])
    alternancia["trocas_de_sinal_na_serie"] = trocas
    alternancia["nota"] = NOTA_INDICATIVA
    gravar_tabela(alternancia.round(6), "conab_alternancia_arabica.csv")
    print(f"  trocas de sinal da variação anual do arábica: {trocas} em {int(alternancia['var_arabica_pct'].notna().sum())} variações")

    figura, eixo = plt.subplots(figsize=(12, 4.8))
    cores = ["tab:green" if s > 0 else "tab:red" if s < 0 else "gray" for s in alternancia["sinal"].fillna(0)]
    eixo.bar(por_safra["safra"] - 0.2, por_safra["prod_arabica"] / 1000, width=0.4, color=cores, label="arábica (cor: sinal da variação)")
    eixo.bar(por_safra["safra"] + 0.2, por_safra["prod_conilon"] / 1000, width=0.4, color="tab:blue", alpha=0.6, label="conilon")
    eixo.set_ylabel("produção (milhões de sacas), último levantamento da safra")
    eixo.set_title(f"Produção da Conab por safra e bienalidade do arábica\n{NOTA_INDICATIVA}")
    eixo.legend()
    salvar_figura(figura, "20_conab_producao_bienalidade.png")

    figura, eixo = plt.subplots(figsize=(12, 4.8))
    eixo.step(dataset["mes"], dataset["conab_var_prod_total"], where="post", color="tab:orange",
              label="variação da produção total (Conab, as-of, %)")
    divulgacoes = pd.to_datetime(levantamentos["data_divulgacao"])
    for d in divulgacoes[(divulgacoes >= dataset["mes"].min()) & (divulgacoes <= dataset["mes"].max())]:
        eixo.axvline(d, color="gray", alpha=0.25, linewidth=0.7)
    eixo.set_ylabel("variação da produção total (%)")
    segundo = eixo.twinx()
    segundo.plot(dataset["mes"], dataset["alvo_acum_12m"], color="tab:blue", linewidth=1.2, label="alvo_acum_12m (%)")
    segundo.set_ylabel("variação acumulada do arábica em 12 meses (%)")
    eixo.set_title(f"Conab (degraus as-of; linhas cinza = datas de divulgação) e o alvo\n{NOTA_NAO_INDEPENDENTE}")
    eixo.legend(loc="upper left")
    segundo.legend(loc="upper right")
    salvar_figura(figura, "21_conab_vs_alvo.png")


# ------------------------------------------------------------------ correlações dos blocos (T066)

def correlacoes_blocos(dataset):
    treino = pd.read_csv(config.DADOS_PROCESSADOS / "modelagem_treino.csv", parse_dates=["mes"])
    junto = treino[["mes", "alvo_alta", "alvo_acum_12m"]].merge(
        dataset[["mes"] + config.FEATURES_BLOCO_C + config.FEATURES_BLOCO_B], on="mes", how="left", validate="one_to_one")
    linhas = []
    for variavel in config.FEATURES_BLOCO_C + config.FEATURES_BLOCO_B:
        linhas.append({"variavel": variavel, "bloco": "C" if variavel in config.FEATURES_BLOCO_C else "B",
                       "n_treino": int(junto[variavel].notna().sum()),
                       "corr_alvo_alta": float(junto[variavel].corr(junto["alvo_alta"])),
                       "corr_alvo_acum_12m": float(junto[variavel].corr(junto["alvo_acum_12m"]))})
    tabela = pd.DataFrame(linhas)
    print("\nCorrelação de Pearson das variáveis novas com o alvo, só no treino (72 meses):")
    print(tabela.round(4).to_string(index=False))
    gravar_tabela(tabela.round(6), "correlacao_blocos_alvo_treino.csv")


def main():
    analise = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analise.add_argument("--so-clima", action="store_true", help="só as saídas do clima da Bahia, sem Conab e sem alvo")
    argumentos = analise.parse_args()
    config.TABELAS.mkdir(parents=True, exist_ok=True)
    config.FIGURAS.mkdir(parents=True, exist_ok=True)
    clima()
    if argumentos.so_clima:
        print("\n--so-clima: Conab, alvo e correlações dos blocos não foram tocados.")
        return
    dataset = pd.read_csv(config.ARQ_DATASET_FASE_D, parse_dates=["mes"])
    conab(dataset)
    correlacoes_blocos(dataset)


if __name__ == "__main__":
    main()
