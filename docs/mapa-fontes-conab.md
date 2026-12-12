# Mapa das fontes da Conab (Fase D, T029)

Conferido em 2026-12-11, a partir das páginas e dos arquivos que o script `src/17_conab_levantamentos.py` conseguiu abrir. O que não foi conferido fica como **lacuna**; nada aqui é suposição.

## 1. Boletim "Acompanhamento da safra brasileira de café" (fonte principal)

| Item | Situação |
|---|---|
| Período | Levantamentos de 2015/1 a 2026/3 listados pelo autor em `dados/brutos/conab/boletins.csv` (46 linhas; o 2º levantamento de 2020 não existe, foi cancelado pela pandemia segundo a nota do autor) |
| Frequência | Quadrimestral: a página da Conab diz que os boletins saem quatro vezes por ano |
| Granularidade | Brasil e UF; café total, arábica e conilon |
| Acesso | `sbicafe.ufv.br` (22 linhas, 2015 a 2021); `www.gov.br/conab` (15 linhas); `antigo.conab.gov.br` (3 linhas: 2021/3, 2021/4 e 2022/1); cópias do Internet Archive (`web.archive.org`, 5 linhas: 2015/2, 2015/4, 2022/2, 2022/3 e 2022/4); 2015/3 sem url (46 = 22 + 15 + 5 + 3 + 1) |
| Formato | PDF; conferidos 8 arquivos que começam com `%PDF-` |
| Tabelas usadas | "TABELA 1 – Comparativo de área em produção, produtividade e produção de café total", "TABELA 2 – Café arábica" e "TABELA 3 – Café conilon". A numeração e o texto dos títulos variam por época (2015 a 2020: "Tabela 21", "Tabela 4" etc., em minúsculas; 2021 em diante: maiúsculas). Em 2021/2 e 2022/2 só existe a tabela de café total. Os levantamentos de janeiro (2015 a 2021) trazem a safra atual como faixa inferior/superior (13 colunas), e 2022/3 tem colunas desalinhadas: o extrator deixa essas células vazias para o autor |
| Uso no projeto | Produção em mil sacas (safra atual e anterior) para as variáveis `conab_var_prod_total` e `conab_bienal_arabica`, aplicadas pela regra "as-of" da data de divulgação (`conab_asof.py`) |
| Data de divulgação | Vem da curadoria do autor (`boletins.csv`, colunas `data_divulgacao`, `data_aproximada` e `fonte_da_data`); nunca da data impressa no boletim |

### Acesso em 2026-12-11 (execuções da T036)

Com o `boletins.csv` de SHA-256 `5e3d959f...` (46 linhas): **42 PDFs baixados**, todos começando com `%PDF-` e com o SHA-256 gravado em `pdf_manifesto.csv`, e **4 faltantes**.

| Origem | Resultado |
|---|---|
| SBICafé (UFV), coleção "CONAB - Acompanhamento da Safra Brasileira" (2014-01 a 2021-05), 22 linhas | PDFs baixados e conferidos; nenhuma página de verificação contra robôs apareceu |
| `www.gov.br/conab`, 15 linhas | PDFs baixados e conferidos |
| Internet Archive (`web.archive.org`), 5 linhas (2015/2, 2015/4, 2022/2, 2022/3, 2022/4) | PDFs baixados e conferidos (o de 2022/2 tem cerca de 27 MB) |
| `antigo.conab.gov.br` | Falha de verificação do certificado TLS (a verificação não foi desligada), 3 linhas: 2021/3, 2021/4 e 2022/1 |
| Sem url | 2015/3 (fora da cobertura mínima) |

Faltantes: 2015/3 (sem nenhuma fonte; fica fora do `conab_levantamentos.csv` e é listada como levantamento faltante) e 2021/3, 2021/4 e 2022/1, cuja fonte alternativa são as tabelas de dados oficiais da Conab (.xls) em `dados/brutos/conab/tabelas_xls.csv`: baixadas para `dados/brutos/conab/xls/`, com assinatura `d0cf11e0a1b11ae1` e SHA-256 conferidos. O autor transcreve essas três linhas na T038.

## 2. Séries históricas da Conab (`CafeTotalSerieHist.xls`, `CafeArbicaSerieHist.xls`, `CafeConilonSerieHist.xls`)

| Item | Situação |
|---|---|
| Existência da página | A página `.../safras/series-historicas/cafe` existe (publicada em 07/05/2025, 14h59) |
| Período, frequência, granularidade, formato e nomes dos arquivos | **Lacuna**: o conteúdo da página não pôde ser lido nesta coleta, então não foi conferido |
| Uso no projeto | Só plano B para os levantamentos (decisão do autor, com aprovação explícita; seção 10 do prompt). Não é usada em nenhum cálculo |

## 3. Repositório SBICafé da UFV e demais fontes

| Item | Situação |
|---|---|
| SBICafé (UFV) | Repositório da UFV com a coleção "CONAB - Acompanhamento da Safra Brasileira" (2014-01 a 2021-05); fonte dos boletins de 2015 a 2021 no `boletins.csv` (22 linhas, domínio `sbicafe.ufv.br`). Acessado e conferido em 2026-12-11 |
| `www.sapc.embrapa.br` | Os endereços antigos nesse domínio não abriram na primeira coleta e não estão mais no `boletins.csv` atual |
| Notícias usadas só para a data de divulgação | Listadas linha a linha na coluna `fonte_da_data` de `boletins.csv`; servem apenas para a data pública, nunca para valores de produção |

## 4. Resultado da extração e da conferência (T034 a T039)

- 45 levantamentos: 42 PDFs (pdfplumber) e 3 `.xls` oficiais (xlrd: 2021/3, 2021/4 e 2022/1). 2015/3 fica de fora (fora da cobertura mínima).
- Conferência **automática**: obrigatórias preenchidas; arábica + conilon = total (±1,0); o `anterior` contra o último levantamento da safra anterior só registra a revisão. 45 de 45 com `conferido = sim`.
- Faixa inferior/superior (janeiros, 2015/2, 2015/4 e 2021/3): ponto médio. Desde 2022: valor único (2022/1: coluna "inferior" da planilha).
- 2021/2 e 2022/2: arábica e conilon do texto (p. 10, 26 e 28/29); anterior de arábica e de conilon vazios.
- 2021/3 e 2021/4: soma do anterior −29,9 aceita (arábica 2020: 48737,2 na planilha contra 48767,1 nos boletins 2020/4 e 2021/1).
