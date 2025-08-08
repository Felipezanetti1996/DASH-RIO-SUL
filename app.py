
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import io

st.set_page_config(page_title="Dashboard Empresarial - Status de Empresas", layout="wide")

st.markdown("""
# 📊 Dashboard Empresarial
**Resumo de empresas ativas, inativas, assinadas e outros status.**
Carregue um arquivo CSV (exportado do Google Sheets ou Excel) com pelo menos as colunas: `CLIENTE`, `GERENTE`, `CONTAGEM PARA RENOVAÇÃO` e opcionalmente `Status`, `ÚLTIMA RENOVAÇÃO`.
""")

uploaded_file = st.file_uploader("📁 Carregar CSV", type=["csv","txt"], help="CSV exportado do Google Sheets: File > Publish to web > CSV link or export from Excel")

def process_df(df: pd.DataFrame):
    # Normaliza colunas (case-insensitive)
    df_cols = {c.upper().strip(): c for c in df.columns}
    def get_col(*names):
        for n in names:
            if n.upper() in df_cols:
                return df_cols[n.upper()]
        return None

    cliente_col = get_col('CLIENTE','EMPRESA','NOME')
    gerente_col = get_col('GERENTE','MANAGER')
    contagem_col = get_col('CONTAGEM PARA RENOVAÇÃO','CONTAGEM','DAYS_TO_RENEW','CONTAGEM PARA RENOVACAO')
    status_col = get_col('STATUS')
    ultima_col = get_col('ÚLTIMA RENOVAÇÃO','ULTIMA RENOVACAO','DATA ÚLTIMO BORDERÔ','ULTIMA RENOVACAO')

    df2 = pd.DataFrame()
    df2['CLIENTE'] = df[cliente_col].astype(str).fillna('-') if cliente_col else df.index.astype(str)
    df2['GERENTE'] = df[gerente_col].astype(str).fillna('SEM GERENTE') if gerente_col else 'SEM GERENTE'
    if contagem_col:
        df2['CONTAGEM'] = pd.to_numeric(df[contagem_col], errors='coerce').fillna(0).astype(int)
    else:
        df2['CONTAGEM'] = 0
    if status_col:
        df2['STATUS'] = df[status_col].astype(str).fillna('').str.strip()
    else:
        # infer status
        df2['STATUS'] = df2['CONTAGEM'].apply(lambda x: 'Inativa' if x < 0 else 'Ativa')
    if ultima_col:
        df2['ULTIMA_RENOVACAO'] = df[ultima_col].astype(str).fillna('-')
    else:
        df2['ULTIMA_RENOVACAO'] = '-'
    # Normaliza status common terms
    df2['STATUS'] = df2['STATUS'].replace({
        'Renovada':'Ativa',
        'Renovado':'Ativa',
        'Ativo':'Ativa',
        'Ativa':'Ativa',
        'Bloqueada':'Inativa',
        'Inativo':'Inativa',
        'Inativa':'Inativa'
    }).fillna('Outros')
    return df2

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception:
        uploaded_file.seek(0)
        df = pd.read_csv(io.StringIO(uploaded_file.getvalue().decode('utf-8')))

    data = process_df(df)

    # KPIs
    total = len(data)
    inativas = data['STATUS'].str.lower().str.contains('inativa').sum()
    ativas = data['STATUS'].str.lower().str.contains('ativa').sum()
    outros = total - inativas - ativas

    col1, col2, col3, col4 = st.columns([2,1,1,1])
    with col1:
        st.metric("Total de Empresas", total)
    with col2:
        st.metric("Empresas Inativas", inativas)
    with col3:
        st.metric("Empresas Ativas", ativas)
    with col4:
        st.metric("Outros Status", outros)

    # Filtros
    st.markdown("### 🔎 Filtros")
    c1, c2, c3 = st.columns([1,2,2])
    managers = ['Todos'] + sorted(data['GERENTE'].unique().tolist())
    statuses = ['Todos'] + sorted(data['STATUS'].unique().tolist())
    with c1:
        search = st.text_input("Pesquisar por empresa")
    with c2:
        sel_manager = st.selectbox("Gerente", managers)
    with c3:
        sel_status = st.selectbox("Status", statuses)

    df_filtered = data.copy()
    if search:
        df_filtered = df_filtered[df_filtered['CLIENTE'].str.contains(search, case=False)]
    if sel_manager != 'Todos':
        df_filtered = df_filtered[df_filtered['GERENTE']==sel_manager]
    if sel_status != 'Todos':
        df_filtered = df_filtered[df_filtered['STATUS']==sel_status]

    # Gráficos
    st.markdown("### 📈 Visualizações")
    st.write("Distribuição por status")
    fig1, ax1 = plt.subplots(figsize=(4,3))
    status_counts = df_filtered['STATUS'].value_counts()
    ax1.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%', startangle=140)
    ax1.axis('equal')
    st.pyplot(fig1, use_container_width=True)

    st.write("Empresas por gerente (top 20)")
    fig2, ax2 = plt.subplots(figsize=(8,4))
    gerente_counts = df_filtered['GERENTE'].value_counts().head(20)
    gerente_counts.plot(kind='barh', ax=ax2)
    ax2.invert_yaxis()
    st.pyplot(fig2, use_container_width=True)

    # Tabela
    st.markdown("### 📋 Tabela detalhada")
    st.dataframe(df_filtered.rename(columns={'CLIENTE':'Empresa','GERENTE':'Gerente','CONTAGEM':'Contagem','STATUS':'Status','ULTIMA_RENOVACAO':'Última Renovação'}).reset_index(drop=True), height=400)

    # Export CSV filtrado
    csv_bytes = df_filtered.to_csv(index=False).encode('utf-8')
    st.download_button("⬇️ Baixar dados filtrados (CSV)", data=csv_bytes, file_name="dados_filtrados.csv", mime="text/csv")

    # Insight simples
    st.markdown("### 💡 Insight Rápido")
    st.write(f"Empresas ativadas: **{ativas}** — Inativas: **{inativas}** — Outros: **{outros}**")
else:
    st.info("Carregue um CSV para começar. Você pode exportar do Google Sheets como CSV ou usar um arquivo Excel salvo como CSV.")
