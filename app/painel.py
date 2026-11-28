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
    "Painel só de leitura. Os números vêm das tabelas geradas pelos scripts 01 a 16."
)

aba_prev, aba_met, aba_drift, aba_lim = st.tabs(
    ["Previsão", "Métricas e variáveis", "Drift", "Limitações"]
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

    st.subheader("Previsão do último mês")
    resultado = mais_recente("previsao_lote_*.csv", "16")
    if resultado is not None:
        previsao, nome = resultado
        st.write(
            f"Mês de referência: **{previsao['mes'].iloc[0]}**. "
            f"Janela prevista: **{previsao['janela_prevista'].iloc[0]}**."
        )
        colunas = st.columns(len(previsao))
        for coluna, (_, linha) in zip(colunas, previsao.iterrows()):
            papel = "modelo final" if linha["papel"] == "final" else "comparação"
            coluna.metric(
                f"{linha['modelo']} ({papel})",
                f"Classe: {linha['classe_prevista']}",
                f"Probabilidade de alta: {linha['proba_alta']:.2%}",
                delta_color="off",
            )
        st.warning(previsao["aviso"].iloc[0])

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

with aba_drift:
    st.subheader("Controle de mudança nos dados (drift)")
    resultado = mais_recente("monitoramento_drift_*.csv", "16")
    if resultado is not None:
        drift, nome = resultado
        limite = drift["limite_z"].iloc[0]
        alertas = drift[drift["alerta"] == "ALERTA"]
        if alertas.empty:
            st.success(
                f"Nenhum alerta em {len(drift)} variáveis: todas com |z| ≤ {limite} "
                f"em relação à média e ao desvio do treino (mês {drift['mes'].iloc[0]})."
            )
        else:
            st.error(
                f"{len(alertas)} variável(is) com |z| > {limite}: "
                + ", ".join(alertas["variavel"])
            )
        st.dataframe(drift.round(4), hide_index=True)

with aba_lim:
    st.subheader("Limitações")
    st.markdown(
        """
1. **Teste pequeno:** 33 meses, cerca de 3 janelas independentes de 12 meses.
   Todas as métricas são indicativas.
2. **Escolha posterior ao teste:** o Random Forest foi escolhido depois da avaliação
   no teste; a validação cruzada favoreceu a regressão logística
   (macro-F1 agrupado 0,7778 contra 0,5982).
3. **Só arábica no modelo principal:** o café moído vendido no Brasil é em geral um
   blend de arábica e conilon; o robusta aparece apenas na análise de sensibilidade.
4. **Previsões indicativas:** não são recomendação de compra, venda ou estocagem.
5. **Dados até 2026-09:** o retrato dos dados é fixo; meses novos exigem nova coleta
   e podem mudar os números.
"""
    )
