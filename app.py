#!/usr/bin/env python3
"""
Dashboard interativo de vendas.

Lê dados/vendas_exemplo.csv (180 vendas fictícias de uma loja), calcula a
receita de cada venda (quantidade x preço unitário) e mostra KPIs e gráficos
que mudam conforme os filtros da barra lateral (mês, categoria, região e
produto).

Como rodar:
    streamlit run app.py

Depois é só abrir o endereço que aparece no terminal (http://localhost:8501).
"""

from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).parent
ARQUIVO_DADOS = BASE / "dados" / "vendas_exemplo.csv"

DIAS_SEMANA = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


@st.cache_data
def carregar_dados() -> pd.DataFrame:
    """Lê o CSV e cria duas colunas novas: receita e mês.

    O @st.cache_data faz o Streamlit guardar o resultado em memória, então
    o arquivo só é lido uma vez. Os filtros depois só recortam essa tabela.
    """
    df = pd.read_csv(ARQUIVO_DADOS, parse_dates=["data"])
    df["receita"] = df["quantidade"] * df["preco_unitario"]
    df["mes"] = df["data"].dt.to_period("M").astype(str)
    return df


def aplicar_filtros(df: pd.DataFrame, meses, categorias, regioes, produtos=None) -> pd.DataFrame:
    """Devolve só as linhas que passam nos filtros escolhidos na sidebar.

    Se produtos for None, considera todos os produtos (comportamento antigo).
    """
    if produtos is None:
        produtos = df["produto"].unique()
    filtrado = df[
        df["mes"].isin(meses)
        & df["categoria"].isin(categorias)
        & df["regiao"].isin(regioes)
        & df["produto"].isin(produtos)
    ]
    return filtrado


def receita_por_dia_semana(df: pd.DataFrame) -> pd.Series:
    """Receita total por dia da semana, sempre na ordem segunda a domingo.

    Dias sem venda no recorte aparecem com zero, para o gráfico manter
    as 7 barras na mesma ordem.
    """
    por_dia = (
        df.groupby(df["data"].dt.dayofweek)["receita"]
        .sum()
        .reindex(range(7), fill_value=0)
    )
    por_dia.index = DIAS_SEMANA
    return por_dia


def periodo_filtrado(df: pd.DataFrame):
    """Primeira e última data de venda do recorte, como datas.

    Devolve (None, None) se o recorte estiver vazio.
    """
    if df.empty:
        return None, None
    return df["data"].min(), df["data"].max()


def main() -> None:
    st.set_page_config(page_title="Dashboard de Vendas", layout="wide")
    st.title("Dashboard de Vendas 2026")
    st.write(
        "Painel interativo das vendas de uma loja fictícia de tecnologia. "
        "Use os filtros ao lado para recortar os dados por mês, categoria, "
        "região e produto."
    )

    df = carregar_dados()

    # ---------- Filtros (barra lateral) ----------
    st.sidebar.header("Filtros")
    meses = st.sidebar.multiselect(
        "Mês",
        options=sorted(df["mes"].unique()),
        default=sorted(df["mes"].unique()),
    )
    categorias = st.sidebar.multiselect(
        "Categoria",
        options=sorted(df["categoria"].unique()),
        default=sorted(df["categoria"].unique()),
    )
    regioes = st.sidebar.multiselect(
        "Região",
        options=sorted(df["regiao"].unique()),
        default=sorted(df["regiao"].unique()),
    )
    produtos = st.sidebar.multiselect(
        "Produto",
        options=sorted(df["produto"].unique()),
        default=sorted(df["produto"].unique()),
    )

    filtrado = aplicar_filtros(df, meses, categorias, regioes, produtos)

    if filtrado.empty:
        st.warning("Nenhuma venda corresponde aos filtros escolhidos. Ajuste os filtros.")
        return

    # ---------- KPIs: os números principais + período do recorte ----------
    receita_total = filtrado["receita"].sum()
    ticket_medio = filtrado["receita"].mean()
    numero_vendas = len(filtrado)
    primeira, ultima = periodo_filtrado(filtrado)
    periodo = f"{primeira:%d/%m/%Y} a {ultima:%d/%m/%Y}"

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Receita total", f"R$ {receita_total:,.2f}")
    col2.metric("Ticket médio por venda", f"R$ {ticket_medio:,.2f}")
    col3.metric("Número de vendas", f"{numero_vendas}")
    col4.metric("Período", periodo)

    # ---------- Gráficos ----------
    st.subheader("Receita mensal")
    por_mes = filtrado.groupby("mes")["receita"].sum()
    st.bar_chart(por_mes, y_label="Receita (R$)")

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Receita por categoria")
        por_categoria = filtrado.groupby("categoria")["receita"].sum().sort_values(ascending=False)
        st.bar_chart(por_categoria, y_label="Receita (R$)")
    with col_b:
        st.subheader("Receita por região")
        por_regiao = filtrado.groupby("regiao")["receita"].sum().sort_values(ascending=False)
        st.bar_chart(por_regiao, y_label="Receita (R$)")

    st.subheader("Top 5 produtos por receita")
    top_produtos = filtrado.groupby("produto")["receita"].sum().sort_values(ascending=False).head(5)
    st.bar_chart(top_produtos, y_label="Receita (R$)")

    st.subheader("Receita por dia da semana")
    por_dia = receita_por_dia_semana(filtrado)
    st.bar_chart(por_dia, y_label="Receita (R$)")

    # ---------- Tabela com os dados filtrados ----------
    st.subheader("Vendas filtradas")
    st.dataframe(filtrado.sort_values("data"), use_container_width=True)
    st.download_button(
        "Baixar vendas filtradas (CSV)",
        data=filtrado.to_csv(index=False).encode("utf-8"),
        file_name="vendas_filtradas.csv",
        mime="text/csv",
    )

    st.caption(
        f"Fonte: dados/vendas_exemplo.csv, {len(df)} vendas de 02/01/2026 a 29/11/2026. "
        "Dados fictícios, gerados com semente fixa no projeto 1 (analise-exploratoria-vendas)."
    )


if __name__ == "__main__":
    main()
