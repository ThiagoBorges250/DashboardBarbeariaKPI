import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta

# ============================================================
# CONFIGURAÇÃO DA PÁGINA
# ============================================================
st.set_page_config(
    page_title="Barbearia · Dashboard KPI",
    page_icon="✂️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# CSS PERSONALIZADO — TEMA ESCURO SOFISTICADO
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* ---- Reset geral ---- */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* ---- Fundo principal ---- */
.stApp {
    background: #0d0d0d;
    color: #f0ece4;
}

/* ---- Sidebar ---- */
[data-testid="stSidebar"] {
    background: #141414;
    border-right: 1px solid #2a2a2a;
}
[data-testid="stSidebar"] * {
    color: #c8c2b8 !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #f0ece4 !important;
    font-family: 'Syne', sans-serif !important;
}

/* ---- Título principal ---- */
h1 {
    font-family: 'Syne', sans-serif !important;
    font-weight: 800 !important;
    font-size: 2.4rem !important;
    letter-spacing: -0.5px;
    color: #f0ece4 !important;
}
h2, h3 {
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    color: #f0ece4 !important;
}

/* ---- Cards KPI ---- */
[data-testid="metric-container"] {
    background: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 12px;
    padding: 20px 24px !important;
    transition: border-color 0.2s;
}
[data-testid="metric-container"]:hover {
    border-color: #c9a84c;
}
[data-testid="stMetricLabel"] {
    font-size: 0.78rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    color: #888 !important;
}
[data-testid="stMetricValue"] {
    font-family: 'Syne', sans-serif !important;
    font-size: 1.9rem !important;
    font-weight: 800 !important;
    color: #c9a84c !important;
}
[data-testid="stMetricDelta"] svg { display: none; }

/* ---- Seção de gráficos ---- */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #c9a84c;
    margin-bottom: 4px;
    margin-top: 32px;
}
.section-line {
    height: 1px;
    background: linear-gradient(90deg, #c9a84c 0%, transparent 80%);
    margin-bottom: 20px;
}

/* ---- Dataframe ---- */
[data-testid="stDataFrame"] {
    border: 1px solid #2a2a2a;
    border-radius: 10px;
    overflow: hidden;
}

/* ---- Inputs / Selects ---- */
[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    background-color: #1a1a1a !important;
    border-color: #2a2a2a !important;
    color: #f0ece4 !important;
}

/* ---- Divider ---- */
hr {
    border-color: #2a2a2a !important;
}

/* ---- Badge de status ---- */
.badge-concluido { color: #4ade80; font-weight: 600; }
.badge-cancelado { color: #f87171; font-weight: 600; }
.badge-pendente  { color: #facc15; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# PALETA DE CORES DOS GRÁFICOS
# ============================================================
CORES = ["#c9a84c", "#e8c87a", "#f0dfa0", "#8a6d2f", "#5a4520",
         "#d4a843", "#b8922e", "#a07820"]
TEMPLATE = dict(
    layout=go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c8c2b8", family="DM Sans"),
        xaxis=dict(gridcolor="#1f1f1f", linecolor="#2a2a2a", tickfont=dict(color="#888")),
        yaxis=dict(gridcolor="#1f1f1f", linecolor="#2a2a2a", tickfont=dict(color="#888")),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#c8c2b8")),
        margin=dict(t=40, b=40, l=20, r=20),
    )
)

# ============================================================
# CONEXÃO COM O BANCO DE DADOS
# ============================================================
@st.cache_resource
def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="Trabalho_KPI",
        user="postgres",
        password="root",
        port="5432",
    )

# ============================================================
# QUERIES SQL ANALÍTICAS
# ============================================================

# ── QUERY 1: dados completos dos agendamentos ──────────────
QUERY_AGENDAMENTOS = """
SELECT
    a.id,
    c.nome          AS cliente,
    b.nome          AS barbeiro,
    s.nome          AS servico,
    s.preco,
    a.data_hora,
    a.status,
    DATE(a.data_hora)                         AS data,
    TO_CHAR(a.data_hora, 'YYYY-MM')           AS mes_ano,
    EXTRACT(DOW FROM a.data_hora)             AS dia_semana_num,
    TO_CHAR(a.data_hora, 'Day')               AS dia_semana
FROM agendamentos a
INNER JOIN clientes c ON a.cliente_id = c.id
INNER JOIN barbeiros b ON a.barbeiro_id = b.id
INNER JOIN servicos s ON a.servico_id = s.id
ORDER BY a.data_hora DESC;
"""

# ── QUERY 2: faturamento mensal (analítica) ────────────────
QUERY_FATURAMENTO_MENSAL = """
SELECT
    TO_CHAR(a.data_hora, 'YYYY-MM')  AS mes,
    COUNT(*)                          AS total_agendamentos,
    SUM(s.preco)                      AS faturamento_total,
    ROUND(AVG(s.preco)::numeric, 2)   AS ticket_medio,
    COUNT(CASE WHEN a.status = 'concluido' THEN 1 END) AS concluidos,
    COUNT(CASE WHEN a.status = 'cancelado' THEN 1 END) AS cancelados
FROM agendamentos a
INNER JOIN servicos s ON a.servico_id = s.id
GROUP BY TO_CHAR(a.data_hora, 'YYYY-MM')
ORDER BY mes ASC;
"""

# ── QUERY 3: ranking de serviços (analítica) ───────────────
QUERY_RANKING_SERVICOS = """
SELECT
    s.nome                           AS servico,
    COUNT(*)                          AS total_realizados,
    SUM(s.preco)                      AS faturamento,
    ROUND(AVG(s.preco)::numeric, 2)   AS preco_medio,
    MAX(s.preco)                      AS preco_max,
    MIN(s.preco)                      AS preco_min
FROM agendamentos a
INNER JOIN servicos s ON a.servico_id = s.id
WHERE a.status = 'concluido'
GROUP BY s.nome
ORDER BY faturamento DESC;
"""

# ── QUERY 4: desempenho por barbeiro (analítica) ───────────
QUERY_BARBEIROS = """
SELECT
    b.nome                                     AS barbeiro,
    COUNT(*)                                    AS total_atendimentos,
    COUNT(CASE WHEN a.status = 'concluido' THEN 1 END) AS concluidos,
    COUNT(CASE WHEN a.status = 'cancelado' THEN 1 END) AS cancelados,
    SUM(CASE WHEN a.status = 'concluido' THEN s.preco ELSE 0 END) AS faturamento,
    ROUND(
        (COUNT(CASE WHEN a.status = 'concluido' THEN 1 END) * 100.0 / COUNT(*))::numeric, 1
    ) AS taxa_conclusao
FROM agendamentos a
INNER JOIN barbeiros b ON a.barbeiro_id = b.id
INNER JOIN servicos s ON a.servico_id = s.id
GROUP BY b.nome
ORDER BY faturamento DESC;
"""

# ============================================================
# CARREGAMENTO DOS DADOS
# ============================================================
@st.cache_data(ttl=300)
def carregar_dados():
    conn = get_connection()
    df           = pd.read_sql(QUERY_AGENDAMENTOS, conn)
    df_mensal    = pd.read_sql(QUERY_FATURAMENTO_MENSAL, conn)
    df_servicos  = pd.read_sql(QUERY_RANKING_SERVICOS, conn)
    df_barbeiros = pd.read_sql(QUERY_BARBEIROS, conn)
    return df, df_mensal, df_servicos, df_barbeiros

try:
    df, df_mensal, df_servicos, df_barbeiros = carregar_dados()
    df["data_hora"] = pd.to_datetime(df["data_hora"])
    df["data"]      = pd.to_datetime(df["data"])
except Exception as e:
    st.error(f"❌ Erro ao conectar ao banco de dados: {e}")
    st.info("Verifique se o PostgreSQL está rodando e as credenciais estão corretas.")
    st.stop()

# ============================================================
# SIDEBAR — FILTROS DINÂMICOS
# ============================================================
with st.sidebar:
    st.markdown("## ✂️ Barbearia")
    st.markdown("### Filtros")
    st.markdown("---")

    # Filtro de data
    data_min = df["data"].min().date()
    data_max = df["data"].max().date()
    st.markdown("**📅 Período**")
    data_inicio = st.date_input("De", value=data_min, min_value=data_min, max_value=data_max)
    data_fim    = st.date_input("Até", value=data_max, min_value=data_min, max_value=data_max)

    st.markdown("---")

    # Filtro de barbeiro
    barbeiros_lista = ["Todos"] + sorted(df["barbeiro"].unique().tolist())
    barbeiro_sel = st.selectbox("✂️ Barbeiro", barbeiros_lista)

    # Filtro de serviço
    servicos_lista = ["Todos"] + sorted(df["servico"].unique().tolist())
    servico_sel = st.selectbox("💈 Serviço", servicos_lista)

    # Filtro de status
    status_opcoes = ["Todos"] + sorted(df["status"].unique().tolist())
    status_sel = st.selectbox("📌 Status", status_opcoes)

    st.markdown("---")
    st.caption("Dashboard gerado com Streamlit + PostgreSQL")

# ============================================================
# APLICAR FILTROS
# ============================================================
mask = (
    (df["data"].dt.date >= data_inicio) &
    (df["data"].dt.date <= data_fim)
)
if barbeiro_sel != "Todos":
    mask &= df["barbeiro"] == barbeiro_sel
if servico_sel != "Todos":
    mask &= df["servico"] == servico_sel
if status_sel != "Todos":
    mask &= df["status"] == status_sel

df_f = df[mask].copy()

# ============================================================
# CABEÇALHO
# ============================================================
st.markdown("# ✂️ Dashboard · Barbearia")
st.markdown(
    f"<span style='color:#888;font-size:0.9rem'>Período: "
    f"<b style='color:#c8c2b8'>{data_inicio.strftime('%d/%m/%Y')}</b> até "
    f"<b style='color:#c8c2b8'>{data_fim.strftime('%d/%m/%Y')}</b> &nbsp;·&nbsp; "
    f"{len(df_f)} registros encontrados</span>",
    unsafe_allow_html=True,
)
st.markdown("---")

# ============================================================
# KPIs — LINHA 1
# ============================================================
df_concluidos = df_f[df_f["status"] == "concluido"]

faturamento      = df_concluidos["preco"].sum()
total_agend      = len(df_f)
qtd_concluidos   = len(df_concluidos)
qtd_cancelados   = len(df_f[df_f["status"] == "cancelado"])
ticket_medio     = df_concluidos["preco"].mean() if len(df_concluidos) else 0
taxa_conclusao   = (qtd_concluidos / total_agend * 100) if total_agend else 0

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("💰 Faturamento", f"R$ {faturamento:,.2f}")
with col2:
    st.metric("📅 Agendamentos", total_agend)
with col3:
    st.metric("✅ Concluídos", qtd_concluidos)
with col4:
    st.metric("❌ Cancelados", qtd_cancelados)
with col5:
    st.metric("🎯 Ticket Médio", f"R$ {ticket_medio:,.2f}")

st.markdown("---")

# ============================================================
# GRÁFICO 1 — FATURAMENTO MENSAL (linha + área)
# ============================================================
st.markdown('<div class="section-title">Evolução do Faturamento Mensal</div>'
            '<div class="section-line"></div>', unsafe_allow_html=True)

df_mes = (
    df_concluidos
    .groupby("mes_ano")["preco"]
    .sum()
    .reset_index()
    .rename(columns={"mes_ano": "Mês", "preco": "Faturamento (R$)"})
    .sort_values("Mês")
)

fig_linha = go.Figure()
fig_linha.add_trace(go.Scatter(
    x=df_mes["Mês"],
    y=df_mes["Faturamento (R$)"],
    mode="lines+markers",
    fill="tozeroy",
    fillcolor="rgba(201,168,76,0.12)",
    line=dict(color="#c9a84c", width=3),
    marker=dict(size=8, color="#c9a84c", line=dict(color="#0d0d0d", width=2)),
    name="Faturamento",
))
fig_linha.update_layout(
    **TEMPLATE["layout"].to_plotly_json(),
    height=320,
    title=None,
    hovermode="x unified",
)
st.plotly_chart(fig_linha, use_container_width=True)

# ============================================================
# GRÁFICO 2 + 3 — SERVIÇOS & STATUS (barra + pizza)
# ============================================================
col_a, col_b = st.columns([3, 2])

with col_a:
    st.markdown('<div class="section-title">Serviços Mais Realizados</div>'
                '<div class="section-line"></div>', unsafe_allow_html=True)

    df_srv = (
        df_concluidos
        .groupby("servico")["preco"]
        .agg(["count", "sum"])
        .reset_index()
        .rename(columns={"servico": "Serviço", "count": "Qtd", "sum": "Faturamento"})
        .sort_values("Qtd", ascending=True)
    )

    fig_bar = go.Figure(go.Bar(
        x=df_srv["Qtd"],
        y=df_srv["Serviço"],
        orientation="h",
        marker=dict(
            color=df_srv["Qtd"],
            colorscale=[[0, "#5a4520"], [1, "#c9a84c"]],
            showscale=False,
        ),
        text=df_srv["Qtd"],
        textposition="outside",
        textfont=dict(color="#c8c2b8"),
        customdata=df_srv["Faturamento"],
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Realizados: %{x}<br>"
            "Faturamento: R$ %{customdata:,.2f}<extra></extra>"
        ),
    ))
    fig_bar.update_layout(
        **TEMPLATE["layout"].to_plotly_json(),
        height=320,
        title=None,
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_b:
    st.markdown('<div class="section-title">Distribuição por Status</div>'
                '<div class="section-line"></div>', unsafe_allow_html=True)

    df_status = df_f["status"].value_counts().reset_index()
    df_status.columns = ["Status", "Qtd"]

    CORES_STATUS = {
        "concluido": "#4ade80",
        "cancelado": "#f87171",
        "pendente":  "#facc15",
        "agendado":  "#60a5fa",
    }
    cores_pizza = [CORES_STATUS.get(s, "#c9a84c") for s in df_status["Status"]]

    fig_pizza = go.Figure(go.Pie(
        labels=df_status["Status"],
        values=df_status["Qtd"],
        hole=0.55,
        marker=dict(colors=cores_pizza, line=dict(color="#0d0d0d", width=2)),
        textfont=dict(color="#f0ece4", size=13),
        hovertemplate="<b>%{label}</b><br>Qtd: %{value}<br>%{percent}<extra></extra>",
    ))
    layout_pizza = TEMPLATE["layout"].to_plotly_json()

layout_pizza["legend"] = dict(
    orientation="h",
    y=-0.1,
    x=0.5,
    xanchor="center"
)

fig_pizza.update_layout(
    **layout_pizza,
    height=320,
    title=None,
)
# ============================================================
# GRÁFICO 4 — DESEMPENHO POR BARBEIRO (barra agrupada)
# ============================================================
st.markdown('<div class="section-title">Desempenho por Barbeiro</div>'
            '<div class="section-line"></div>', unsafe_allow_html=True)

df_barb_f = (
    df_f.groupby(["barbeiro", "status"])
    .size()
    .reset_index(name="qtd")
)

fig_barb = px.bar(
    df_barb_f,
    x="barbeiro",
    y="qtd",
    color="status",
    color_discrete_map={
        "concluido": "#c9a84c",
        "cancelado": "#f87171",
        "pendente":  "#facc15",
        "agendado":  "#60a5fa",
    },
    barmode="group",
    labels={"barbeiro": "Barbeiro", "qtd": "Quantidade", "status": "Status"},
)
fig_barb.update_layout(
    **TEMPLATE["layout"].to_plotly_json(),
    height=340,
    title=None,
)
st.plotly_chart(fig_barb, use_container_width=True)

# ============================================================
# GRÁFICO 5 — AGENDAMENTOS POR DIA DA SEMANA (radar / polar)
# ============================================================
col_c, col_d = st.columns([2, 3])

with col_c:
    st.markdown('<div class="section-title">Agendamentos por Dia</div>'
                '<div class="section-line"></div>', unsafe_allow_html=True)

    DIAS = {0: "Dom", 1: "Seg", 2: "Ter", 3: "Qua", 4: "Qui", 5: "Sex", 6: "Sáb"}
    df_dia = (
        df_f.groupby("dia_semana_num")
        .size()
        .reset_index(name="qtd")
    )
    df_dia["dia"] = df_dia["dia_semana_num"].map(DIAS)
    df_dia = df_dia.sort_values("dia_semana_num")

    fig_polar = go.Figure(go.Barpolar(
        r=df_dia["qtd"],
        theta=df_dia["dia"],
        marker=dict(
            color=df_dia["qtd"],
            colorscale=[[0, "#3a2e10"], [1, "#c9a84c"]],
            showscale=False,
            line=dict(color="#0d0d0d", width=1),
        ),
        hovertemplate="<b>%{theta}</b><br>Agendamentos: %{r}<extra></extra>",
    ))
    fig_polar.update_layout(
        **TEMPLATE["layout"].to_plotly_json(),
        height=340,
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(showticklabels=False, gridcolor="#2a2a2a"),
            angularaxis=dict(gridcolor="#2a2a2a", linecolor="#2a2a2a",
                             tickfont=dict(color="#c8c2b8")),
        ),
    )
    st.plotly_chart(fig_polar, use_container_width=True)

with col_d:
    st.markdown('<div class="section-title">Faturamento por Barbeiro</div>'
                '<div class="section-line"></div>', unsafe_allow_html=True)

    df_fat_barb = (
        df_concluidos
        .groupby("barbeiro")["preco"]
        .sum()
        .reset_index()
        .rename(columns={"preco": "Faturamento"})
        .sort_values("Faturamento", ascending=False)
    )

    fig_fat = px.bar(
        df_fat_barb,
        x="barbeiro",
        y="Faturamento",
        color="Faturamento",
        color_continuous_scale=["#3a2e10", "#c9a84c"],
        text=df_fat_barb["Faturamento"].apply(lambda v: f"R$ {v:,.0f}"),
        labels={"barbeiro": "Barbeiro", "Faturamento": "R$"},
    )
    fig_fat.update_traces(textposition="outside", textfont=dict(color="#c8c2b8"))
    fig_fat.update_coloraxes(showscale=False)
    fig_fat.update_layout(
        **TEMPLATE["layout"].to_plotly_json(),
        height=340,
        title=None,
    )
    st.plotly_chart(fig_fat, use_container_width=True)

# ============================================================
# TABELA — RANKING DE SERVIÇOS (query analítica)
# ============================================================
st.markdown('<div class="section-title">Ranking de Serviços</div>'
            '<div class="section-line"></div>', unsafe_allow_html=True)

df_rank = df_servicos.rename(columns={
    "servico":         "Serviço",
    "total_realizados":"Realizados",
    "faturamento":     "Faturamento (R$)",
    "preco_medio":     "Preço Médio (R$)",
    "preco_max":       "Máx (R$)",
    "preco_min":       "Mín (R$)",
})
st.dataframe(
    df_rank.style.format({
        "Faturamento (R$)":  "R$ {:,.2f}",
        "Preço Médio (R$)": "R$ {:,.2f}",
        "Máx (R$)":          "R$ {:,.2f}",
        "Mín (R$)":          "R$ {:,.2f}",
    }).background_gradient(subset=["Faturamento (R$)"], cmap="YlOrBr"),
    use_container_width=True,
    hide_index=True,
)

# ============================================================
# TABELA — ÚLTIMOS AGENDAMENTOS
# ============================================================
st.markdown('<div class="section-title">Últimos Agendamentos</div>'
            '<div class="section-line"></div>', unsafe_allow_html=True)

colunas_exib = ["data_hora", "cliente", "barbeiro", "servico", "preco", "status"]
df_exib = (
    df_f[colunas_exib]
    .sort_values("data_hora", ascending=False)
    .head(10)
    .rename(columns={
        "data_hora": "Data/Hora",
        "cliente":   "Cliente",
        "barbeiro":  "Barbeiro",
        "servico":   "Serviço",
        "preco":     "Valor (R$)",
        "status":    "Status",
    })
)

st.dataframe(
    df_exib.style.format({"Valor (R$)": "R$ {:,.2f}"}),
    use_container_width=True,
    hide_index=True,
)

# ============================================================
# RODAPÉ
# ============================================================
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#444;font-size:0.8rem;padding-bottom:8px'>"
    "Barbearia · Dashboard KPI &nbsp;|&nbsp; Desenvolvido com Streamlit + PostgreSQL"
    "</div>",
    unsafe_allow_html=True,
)
