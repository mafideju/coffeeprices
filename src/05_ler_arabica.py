"""Lê o preço mensal do café arábica e do robusta da planilha 'Pink Sheet' do Banco Mundial (download manual)."""
import pandas as pd

import config


def ler_coluna(bruto, datas, linhas, titulo, nome):
    """Acha a coluna pelo título nas primeiras linhas (cabeçalho) e devolve mes + valor."""
    cabecalho = bruto.iloc[:10].astype(str).apply(lambda col: col.str.strip())
    achou = cabecalho.eq(titulo)
    if not achou.any().any():
        print(bruto.head(8))
        raise SystemExit(f"Não achei '{titulo}'. Confira a planilha acima.")
    coluna = achou.any().idxmax()
    serie = pd.DataFrame({
        "mes": pd.to_datetime(datas[linhas], format="%YM%m"),
        nome: pd.to_numeric(bruto.loc[linhas, coluna], errors="coerce"),
    })
    return serie[serie["mes"].dt.year >= config.ANO_COLETA_INICIO]


def main():
    arquivos = sorted(config.DADOS_BRUTOS.glob("*.xls*"))
    if not arquivos:
        raise SystemExit("Coloque a planilha mensal do Banco Mundial (Pink Sheet) em dados/brutos/ "
                         "(README, passo 3).")
    arquivo = arquivos[0]
    print(f"Lendo {arquivo.name}")

    bruto = pd.read_excel(arquivo, sheet_name="Monthly Prices", header=None)

    # As datas aparecem como 2016M01, 2016M02...
    datas = bruto[0].astype(str).str.strip()
    linhas = datas.str.match(r"^\d{4}M\d{2}$")

    arabica = ler_coluna(bruto, datas, linhas, "Coffee, Arabica", "arabica_usd_kg")
    print(arabica.tail(3))
    arabica.to_csv(config.DADOS_BRUTOS / "arabica.csv", index=False)
    print(f"{len(arabica)} meses salvos (arabica.csv)")

    # Robusta (proxy do conilon), da mesma planilha: sem novo download
    robusta = ler_coluna(bruto, datas, linhas, "Coffee, Robusta", "robusta_usd_kg")
    print(robusta.tail(3))
    robusta.to_csv(config.DADOS_BRUTOS / "robusta.csv", index=False)
    print(f"{len(robusta)} meses salvos (robusta.csv)")


if __name__ == "__main__":
    main()
