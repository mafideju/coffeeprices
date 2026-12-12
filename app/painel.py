"""Painel de implantação (somente leitura): não treina nem grava nada.

Executar da raiz do projeto: streamlit run app/painel.py
"""
import sys
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
import config  # noqa: E402

st.set_page_config(page_title="Café moído: previsão indicativa", layout="wide")


def ler_tabela(caminho, script, **opcoes):
    if not Path(caminho).exists():
        st.warning(f"{Path(caminho).name} não encontrado: rode o script {script}.")
        return None
    return pd.read_csv(caminho, **opcoes)


def mais_recente(padrao, script):
    arquivos = sorted(config.TABELAS.glob(padrao))
    if not arquivos:
        st.warning(f"{padrao} não encontrado: rode o script {script}.")
        return None
    return pd.read_csv(arquivos[-1]), arquivos[-1].stem


st.title("IPCA do café moído: previsão da variação em 12 meses")
st.caption(
    "Painel só de leitura. Os números vêm das tabelas geradas pelos scripts 01 a 22."
)

aba_prev, aba_met, aba_drift, aba_ctx, aba_lim = st.tabs(
    ["Previsão", "Métricas e variáveis", "Drift", "Contexto da família produtora", "Limitações"]
)

with aba_prev:
    st.subheader("Série do IPCA do café moído")
    dados = ler_tabela(config.DADOS_PROCESSADOS / "dataset_mensal.csv", "06")
    if dados is not None:
        nomes = {
            "variacao_mensal": "Variação mensal (%)",
            "acum12_passado": "Variação em 12 meses (%)",
        }
        longa = dados[["mes", *nomes]].rename(columns=nomes).melt(
            "mes", var_name="Série", value_name="Variação (%)"
        )
        longa["mes"] = pd.to_datetime(longa["mes"])
        linhas = (
            alt.Chart(longa)
            .mark_line(point=alt.OverlayMarkDef(size=25))
            .encode(
                x=alt.X("mes:T", title="Mês", axis=alt.Axis(format="%Y-%m")),
                y=alt.Y("Variação (%):Q", title="Variação (%)", scale=alt.Scale(zero=True)),
                color=alt.Color(
                    "Série:N",
                    scale=alt.Scale(
                        domain=list(nomes.values()), range=["#e67e22", "#1f3a93"]
                    ),
                    legend=alt.Legend(orient="top", title=None),
                ),
                tooltip=[
                    alt.Tooltip("mes:T", title="Mês", format="%Y-%m"),
                    "Série:N",
                    alt.Tooltip("Variação (%):Q", format=".2f"),
                ],
            )
        )
        zero = (
            alt.Chart(pd.DataFrame({"y": [0]}))
            .mark_rule(color="black", strokeDash=[4, 4])
            .encode(y=alt.Y("y:Q", title="Variação (%)"))
        )
        st.altair_chart(linhas + zero, width="stretch")
        ultimo = dados.iloc[-1]
        st.caption(
            f"Último mês ({ultimo['mes'][:7]}): variação mensal "
            f"{ultimo['variacao_mensal']:.2f}% e variação em 12 meses "
            f"{ultimo['acum12_passado']:.2f}%. A linha tracejada marca o zero."
        )

    st.subheader("Previsão de produção do último mês")
    resultado = mais_recente("previsao_producao_*.csv", "22")
    if resultado is not None:
        previsao, nome = resultado
        rotulo = nome.removeprefix("previsao_producao_")
        final = previsao.iloc[0]
        st.write(
            f"Mês de referência: **{final['mes']}**. "
            f"Janela prevista: **{final['janela_prevista']}**."
        )
        st.header(f"Estado do mês: {final['estado']}")
        colunas = st.columns(len(previsao))
        for coluna, (_, linha) in zip(colunas, previsao.iterrows()):
            coluna.metric(
                f"{linha['modelo']} ({linha['papel']})",
                f"Classe: {linha['classe_prevista']}",
                f"Probabilidade de alta indicativa: {linha['proba_alta']:.2%}",
                delta_color="off",
            )
        st.subheader("Alertas")
        avisos = ler_tabela(config.TABELAS / f"alertas_{rotulo}.csv", "22")
        if avisos is not None:
            if avisos.empty:
                st.success("Nenhum alerta ativo neste mês (A1 a A5).")
            for _, aviso in avisos.iterrows():
                texto = f"**{aviso['codigo']}**: {aviso['texto']}"
                if aviso["muda_estado"]:
                    st.warning(texto)
                else:
                    st.info(texto)
    for texto in config.TEXTOS_FIXOS_PAINEL:
        st.markdown(f"- {texto}")

with aba_met:
    st.subheader("Métricas completas no teste (33 meses)")
    st.info(config.RESSALVA_ACURACIA)
    metricas = ler_tabela(
        config.TABELAS / "metricas_classificacao_completas.csv", "12"
    )
    if metricas is not None:
        mostrar = metricas.drop(columns=["aviso"], errors="ignore").round(4)
        st.dataframe(
            mostrar,
            hide_index=True,
            column_config={
                c: st.column_config.NumberColumn(format="%.4f")
                for c in mostrar.columns
                if c not in ("modelo", "VN", "FP", "FN", "VP", "n_teste")
            },
        )
        rf = metricas[metricas["modelo"] == config.MODELO_FINAL]
        if not rf.empty:
            rf = rf.iloc[0]
            st.subheader("Matriz de confusão do Random Forest (teste)")
            matriz = pd.DataFrame(
                [[rf["VN"], rf["FP"]], [rf["FN"], rf["VP"]]],
                index=["Real: queda", "Real: alta"],
                columns=["Previsto: queda", "Previsto: alta"],
            ).astype(int)
            st.table(matriz)

    st.subheader("Importância das variáveis")
    imp = ler_tabela(config.TABELAS / "importancia_variaveis.csv", "10")
    if imp is not None:
        esquerda, direita = st.columns(2)
        for coluna, modelo, titulo in (
            (esquerda, "rf_classificacao", "Random Forest (importância)"),
            (direita, "logistica", "Logística (coeficientes)"),
        ):
            parte = imp[(imp["tarefa"] == "classificacao") & (imp["modelo"] == modelo)]
            coluna.write(titulo)
            grafico = (
                alt.Chart(parte)
                .mark_bar()
                .encode(
                    x=alt.X("valor:Q", title="Valor"),
                    y=alt.Y(
                        "variavel:N",
                        sort="-x",
                        title=None,
                        axis=alt.Axis(labelLimit=400),
                    ),
                    tooltip=["variavel:N", alt.Tooltip("valor:Q", format=".4f")],
                )
            )
            coluna.altair_chart(grafico, width="stretch")

    arquivo_modelos = config.DADOS_PROCESSADOS / "modelos_treinados.joblib"
    if arquivo_modelos.exists():
        modelos = joblib.load(arquivo_modelos)
        floresta = modelos["pipelines"][config.MODELO_FINAL].steps[-1][1]
        st.caption(
            "Modelo final carregado do arquivo salvo (sem retreinar): "
            f"{floresta.n_estimators} árvores, max_depth={floresta.max_depth}, "
            f"min_samples_leaf={floresta.min_samples_leaf}, "
            f"class_weight={floresta.class_weight}."
        )
    else:
        st.warning("modelos_treinados.joblib não encontrado: rode o script 09.")

    st.subheader("Modelo de produção (Fase D): comparação das 4 variantes")
    resumo = ler_tabela(config.TABELAS / "modelo_producao_resumo_faseD.csv", "21", dtype=str)
    comparacao = ler_tabela(config.TABELAS / "comparacao_blocos_faseD.csv", "21")
    if resumo is not None and comparacao is not None:
        ordem = ["R", "R+C", "R+B", "R+C+B"]
        macro = comparacao[
            (comparacao["metrica"] == "macro_f1")
            & comparacao["modelo"].isin(["rf_classificacao", "logistica"])
        ]
        tabela = macro.pivot_table(index=["modelo", "variante"], columns="conjunto", values="valor")
        tabela = tabela.reset_index()
        tabela["variante"] = pd.Categorical(tabela["variante"], ordem, ordered=True)
        tabela = tabela.sort_values(["modelo", "variante"])
        st.dataframe(
            tabela.rename(columns={"cv": "macro-F1 na validação cruzada", "teste": "macro-F1 no teste"}),
            hide_index=True,
        )
        st.caption(comparacao[comparacao["conjunto"] == "teste"]["rotulo"].iloc[0])
        variaveis = resumo[resumo["item"] == "variavel"].copy()
        variaveis["ordem"] = variaveis["valor"].astype(int)
        variaveis = variaveis.sort_values("ordem")["nome"].tolist()
        metadados = resumo[resumo["item"] == "metadado"].set_index("nome")["valor"]
        st.write(f"Variante de produção: **{metadados['variante']}**, {len(variaveis)} variáveis.")
        st.write("Variáveis: " + ", ".join(variaveis))
        parametros = resumo[resumo["item"] == "hiperparametro"]
        for modelo, grupo in parametros.groupby("modelo"):
            st.write(f"Hiperparâmetros de {modelo}: " + ", ".join(f"{n}={v}" for n, v in zip(grupo["nome"], grupo["valor"])))
        st.caption("Origem da escolha: " + metadados["origem"])
        importancia = ler_tabela(config.TABELAS / "coeficientes_importancias_faseD.csv", "21")
        if importancia is not None:
            parte = importancia[importancia["variante"] == metadados["variante"]]
            st.subheader("Importância das variáveis de produção")
            esquerda, direita = st.columns(2)
            for coluna, campo, titulo in (
                (esquerda, "importancia_rf", "Random Forest"),
                (direita, "coef_logistica_padronizado", "Logística"),
            ):
                coluna.write(titulo)
                grafico = (
                    alt.Chart(parte)
                    .mark_bar()
                    .encode(
                        x=alt.X(f"{campo}:Q", title="Importância" if campo == "importancia_rf" else "Coeficiente"),
                        y=alt.Y("variavel:N", sort="-x", title=None, axis=alt.Axis(labelLimit=400)),
                        tooltip=["variavel:N", alt.Tooltip(f"{campo}:Q", format=".4f")],
                    )
                )
                coluna.altair_chart(grafico, width="stretch")

with aba_drift:
    st.subheader("Controle de mudança nos dados (drift)")
    resultado = mais_recente("monitoramento_drift_producao_*.csv", "22")
    if resultado is not None:
        drift, nome = resultado
        limite = drift["limite_z"].iloc[0]
        alertas = drift[drift["alerta"] == "ALERTA"]
        if alertas.empty:
            st.success(
                f"Nenhum alerta em {len(drift)} variáveis de produção: todas com |z| ≤ {limite} "
                f"em relação à média e ao desvio do treino (mês {drift['mes'].iloc[0]})."
            )
        else:
            st.error(
                f"{len(alertas)} variável(is) com |z| > {limite}: "
                + ", ".join(alertas["variavel"])
            )
        st.dataframe(drift.round(4), hide_index=True)

with aba_ctx:
    st.subheader("Contexto da família produtora")
    st.caption(
        "Só dados regionais públicos (Conab e NASA POWER). Nada aqui vem da propriedade, "
        "e nada aqui entra no modelo."
    )
    resultado = mais_recente("contexto_conab_*.csv", "22")
    if resultado is not None:
        conab, nome = resultado
        if conab.empty:
            st.warning("Nenhum levantamento da Conab divulgado até o mês de referência.")
        else:
            c = conab.iloc[0]
            st.markdown(
                f"**Produção da Bahia pela Conab** (safra {c['safra']}, {c['levantamento']}º levantamento, "
                f"divulgado em {c['data_divulgacao']})"
            )
            a, b, d = st.columns(3)
            a.metric("Brasil, total (mil sacas)", f"{c['brasil_total_mil_sacas']:,.1f}")
            b.metric("Bahia, total (mil sacas)", f"{c['bahia_total_mil_sacas']:,.1f}")
            d.metric("Bahia, arábica (mil sacas)", f"{c['bahia_arabica_mil_sacas']:,.1f}")
            participacao = c["bahia_total_mil_sacas"] / c["brasil_total_mil_sacas"]
            st.caption(
                f"A Bahia responde por cerca de {participacao:.0%} da produção do Brasil. "
                f"Bienalidade do arábica no Brasil: {c['bienalidade_arabica']}."
            )

    st.markdown("**Chuva em Dom Basílio e Piatã (NASA POWER), últimos 12 meses**")
    resultado = mais_recente("contexto_chuva_bahia_*.csv", "22")
    if resultado is not None:
        chuva, nome = resultado
        rotulo = nome.removeprefix("contexto_chuva_bahia_")
        longa = chuva.melt(
            ["ponto", "mes"],
            value_vars=["chuva_mm_dia", "normal_2015_2022_mm_dia"],
            var_name="Série",
            value_name="mm/dia",
        )
        longa["Série"] = longa["Série"].map(
            {"chuva_mm_dia": "Observada", "normal_2015_2022_mm_dia": "Normal 2015-2022"}
        )
        for ponto, grupo in longa.groupby("ponto"):
            st.write(ponto)
            st.altair_chart(
                alt.Chart(grupo)
                .mark_line(point=True)
                .encode(
                    x=alt.X("mes:N", title="Mês"),
                    y=alt.Y("mm/dia:Q", title="Chuva (mm/dia)"),
                    color=alt.Color("Série:N", legend=alt.Legend(orient="top", title=None)),
                ),
                width="stretch",
            )
        st.markdown("**Alerta A5 (chuva baixa): janela de 3 meses**")
        for ponto, grupo in chuva.groupby("ponto"):
            linha = grupo.iloc[0]
            if linha["situacao_a5"] == "janela incompleta":
                st.warning(f"{ponto}: janela incompleta (falta algum dos 3 meses); nada foi preenchido.")
            else:
                z = "sem z" if pd.isna(linha["z_3m"]) else f"z = {linha['z_3m']:.2f}"
                st.write(
                    f"{ponto}: meses {linha['janela_a5'].replace(';', ', ')}; {z}; situação: {linha['situacao_a5']}."
                )
        avisos = ler_tabela(config.TABELAS / f"alertas_{rotulo}.csv", "22")
        if avisos is not None:
            a5 = avisos[avisos["codigo"] == "A5"]
            if a5.empty:
                st.success("Nenhum alerta A5 neste mês.")
            for texto in a5["texto"]:
                st.info(texto)

with aba_lim:
    st.subheader("Limitações")
    st.markdown(
        """
1. **Teste pequeno:** 33 meses, cerca de 3 janelas independentes de 12 meses.
   Todas as métricas são indicativas.
2. **Escolha posterior ao teste:** o Random Forest foi escolhido depois da avaliação
   no teste; a validação cruzada favoreceu a regressão logística
   (macro-F1 agrupado 0,7778 contra 0,5982). A base de produção com o robusta também
   foi escolhida depois do teste, então as métricas dela não são independentes.
3. **Arábica e robusta:** o café moído vendido no Brasil é em geral um blend de
   arábica e conilon; o modelo de produção usa a variação em 6 e 12 meses do robusta,
   mas não tem dado de custo nem de mistura de nenhuma marca.
4. **Previsões indicativas:** não são recomendação de compra, venda ou estocagem.
5. **Dados até 2026-09:** o retrato dos dados é fixo; meses novos exigem nova coleta
   e podem mudar os números.
6. **Lacunas da Conab:** o levantamento 2015/3 está fora da cobertura mínima. Os de 2021/3,
   2021/4 e 2022/1 vêm das planilhas oficiais (.xls), porque os PDFs não estão disponíveis;
   cinco boletins vêm de cópias do Internet Archive. A soma do anterior de 2021/3 e 2021/4 tem
   diferença de -29,9 mil sacas (planilha da Conab), sem efeito no modelo.
7. **Lacunas do INMET e da Bahia:** a estação de Piatã teve pane no INMET, então o INMET
   serve só de validação e contexto; os alertas usam apenas o NASA POWER. A Bahia responde
   por cerca de 7% da produção do Brasil: o clima dela é contexto, não explica o preço sozinho.
8. **Variáveis da Conab e da Bahia:** foram testadas em blocos e nenhuma superou a base
   de produção em mais de 0,03 de macro-F1; por isso ficaram fora do modelo.
"""
    )
