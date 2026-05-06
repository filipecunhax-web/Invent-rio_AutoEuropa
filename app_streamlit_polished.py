import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Inventário de Materiais", layout="wide")
st.title("Inventário de Materiais da Obra")
st.caption("Pesquisa, filtros e resumo rápido do ficheiro Excel")

FILE = Path("Inventario_de_materiais_obra-REV00.xlsx")
xl = pd.ExcelFile(FILE)

@st.cache_data
def load_lot1():
    df = pd.read_excel(FILE, sheet_name="LOT 1", header=None)
    start = df.notna().sum(axis=1).ge(4).idxmax()
    df = df.iloc[start:, [0,1,2,3]].copy()
    df.columns = ["codigo", "descricao", "unidade", "quantidade"]
    df = df[df["codigo"].notna() & df["descricao"].notna()]
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce")
    return df.reset_index(drop=True)

@st.cache_data
def load_sheet(sheet):
    return pd.read_excel(FILE, sheet_name=sheet)

sheet = st.sidebar.selectbox("Folha", xl.sheet_names)
query = st.sidebar.text_input("Pesquisar")
limit = st.sidebar.slider("Máximo de linhas", 50, 1000, 200, step=50)
show_cols = st.sidebar.multiselect("Colunas a mostrar", options=[], default=[])

if sheet == "LOT 1":
    df = load_lot1()
    col_options = ["codigo", "descricao", "unidade", "quantidade"]
    default_cols = col_options
    cols = st.sidebar.multiselect("Colunas a mostrar", options=col_options, default=default_cols)
    if query:
        q = query.lower().strip()
        mask = df.astype(str).apply(lambda col: col.str.lower().str.contains(q, na=False))
        df = df[mask.any(axis=1)]
    total = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0).sum()
    c1, c2 = st.columns(2)
    c1.metric("Linhas filtradas", len(df))
    c2.metric("Quantidade total", f"{total:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    if cols:
        df = df[cols]
    st.dataframe(df.head(limit), use_container_width=True, height=650)
    st.download_button("Descarregar CSV", df.to_csv(index=False).encode("utf-8-sig"), file_name="LOT_1_filtrado.csv", mime="text/csv")
else:
    df = load_sheet(sheet)
    col_options = list(df.columns.astype(str))
    cols = st.sidebar.multiselect("Colunas a mostrar", options=col_options, default=col_options[:min(8, len(col_options))])
    if query:
        q = query.lower().strip()
        mask = df.astype(str).apply(lambda col: col.str.lower().str.contains(q, na=False))
        df = df[mask.any(axis=1)]
    st.metric("Linhas filtradas", len(df))
    if cols:
        df = df[cols]
    st.dataframe(df.head(limit), use_container_width=True, height=650)
    st.download_button("Descarregar CSV", df.to_csv(index=False).encode("utf-8-sig"), file_name=f"{sheet}.csv", mime="text/csv")

with st.expander("Como usar"):
    st.write("Escolhe a folha, pesquisa um termo e ajusta as colunas visíveis. Depois descarrega o resultado filtrado.")
