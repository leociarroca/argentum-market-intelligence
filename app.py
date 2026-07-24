
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import yfinance as yf


st.set_page_config(
    page_title="Argentum Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container {padding-top: 1.3rem; padding-bottom: 2rem;}
        [data-testid="stMetric"] {
            background: rgba(120,120,120,0.07);
            border: 1px solid rgba(120,120,120,0.18);
            padding: 14px;
            border-radius: 14px;
        }
        .small-note {
            opacity: .72;
            font-size: .85rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

TICKERS = {
    "ALUA.BA": "Aluar",
    "BBAR.BA": "BBVA Argentina",
    "BMA.BA": "Banco Macro",
    "BYMA.BA": "BYMA",
    "CEPU.BA": "Central Puerto",
    "COME.BA": "Sociedad Comercial del Plata",
    "CRES.BA": "Cresud",
    "CVH.BA": "Cablevisión Holding",
    "EDN.BA": "Edenor",
    "GGAL.BA": "Grupo Galicia",
    "IRSA.BA": "IRSA",
    "LOMA.BA": "Loma Negra",
    "METR.BA": "Metrogas",
    "PAMP.BA": "Pampa Energía",
    "SUPV.BA": "Grupo Supervielle",
    "TGNO4.BA": "TGN",
    "TGSU2.BA": "TGS",
    "TRAN.BA": "Transener",
    "TXAR.BA": "Ternium Argentina",
    "VALO.BA": "Banco de Valores",
    "YPFD.BA": "YPF",
}

SECTORES = {
    "ALUA.BA": "Industria", "BBAR.BA": "Bancos", "BMA.BA": "Bancos",
    "BYMA.BA": "Finanzas", "CEPU.BA": "Energía", "COME.BA": "Holding",
    "CRES.BA": "Agro", "CVH.BA": "Telecom", "EDN.BA": "Energía",
    "GGAL.BA": "Bancos", "IRSA.BA": "Real Estate",
    "LOMA.BA": "Construcción", "METR.BA": "Energía",
    "PAMP.BA": "Energía", "SUPV.BA": "Bancos",
    "TGNO4.BA": "Energía", "TGSU2.BA": "Energía",
    "TRAN.BA": "Energía", "TXAR.BA": "Industria",
    "VALO.BA": "Bancos", "YPFD.BA": "Energía",
}

PERIODOS = {
    "1 mes": "1mo",
    "3 meses": "3mo",
    "6 meses": "6mo",
    "1 año": "1y",
}


@st.cache_data(ttl=900, show_spinner=False)
def descargar_historial(periodo: str) -> pd.DataFrame:
    simbolos = list(TICKERS.keys())
    data = yf.download(
        simbolos,
        period=periodo,
        interval="1d",
        group_by="ticker",
        auto_adjust=False,
        progress=False,
        threads=True,
    )

    registros = []
    for ticker in simbolos:
        try:
            bloque = data[ticker].dropna(how="all").copy()
        except Exception:
            continue

        if bloque.empty:
            continue

        bloque = bloque.reset_index()
        bloque["Ticker"] = ticker
        bloque["Empresa"] = TICKERS[ticker]
        bloque["Sector"] = SECTORES.get(ticker, "Sin sector")
        registros.append(bloque)

    if not registros:
        return pd.DataFrame()

    df = pd.concat(registros, ignore_index=True)
    df.rename(columns={"Date": "Fecha"}, inplace=True)
    df["Fecha"] = pd.to_datetime(df["Fecha"]).dt.tz_localize(None)
    df["Variacion_diaria_%"] = (
        df.groupby("Ticker")["Close"].pct_change() * 100
    )
    df["Retorno_acumulado_%"] = (
        df.groupby("Ticker")["Close"]
        .transform(lambda s: (s / s.iloc[0] - 1) * 100)
    )
    df["Volatilidad_20d_%"] = (
        df.groupby("Ticker")["Variacion_diaria_%"]
        .transform(lambda s: s.rolling(20).std() * np.sqrt(252))
    )
    df["Media_20"] = df.groupby("Ticker")["Close"].transform(
        lambda s: s.rolling(20).mean()
    )
    df["Media_50"] = df.groupby("Ticker")["Close"].transform(
        lambda s: s.rolling(50).mean()
    )
    return df


def resumen_actual(df: pd.DataFrame) -> pd.DataFrame:
    ultimos = (
        df.sort_values("Fecha")
        .groupby("Ticker", as_index=False)
        .tail(1)
        .copy()
    )
    primeros = (
        df.sort_values("Fecha")
        .groupby("Ticker", as_index=False)
        .head(1)[["Ticker", "Close"]]
        .rename(columns={"Close": "Close_inicio"})
    )
    ultimos = ultimos.merge(primeros, on="Ticker", how="left")
    ultimos["Retorno_periodo_%"] = (
        (ultimos["Close"] / ultimos["Close_inicio"] - 1) * 100
    )
    return ultimos


st.sidebar.title("⚙️ Panel de control")
periodo_nombre = st.sidebar.selectbox("Período de análisis", list(PERIODOS))
periodo = PERIODOS[periodo_nombre]

if st.sidebar.button("🔄 Actualizar datos", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

with st.spinner("Actualizando mercado argentino..."):
    historico = descargar_historial(periodo)

if historico.empty:
    st.error("No fue posible descargar las cotizaciones. Intentá nuevamente.")
    st.stop()

resumen = resumen_actual(historico)
sectores = sorted(resumen["Sector"].dropna().unique())
sectores_sel = st.sidebar.multiselect(
    "Sectores",
    sectores,
    default=sectores,
)

empresas_disponibles = resumen[resumen["Sector"].isin(sectores_sel)]["Empresa"].tolist()
empresas_sel = st.sidebar.multiselect(
    "Empresas",
    empresas_disponibles,
    default=empresas_disponibles,
)

historico_f = historico[
    historico["Sector"].isin(sectores_sel)
    & historico["Empresa"].isin(empresas_sel)
].copy()
resumen_f = resumen[
    resumen["Sector"].isin(sectores_sel)
    & resumen["Empresa"].isin(empresas_sel)
].copy()

st.title("ARGENTUM MARKET INTELLIGENCE")
st.caption(
    "Centro de inteligencia de mercado · Panel Líder argentino · "
    f"Actualizado {datetime.now().strftime('%d/%m/%Y %H:%M')}"
)

if resumen_f.empty:
    st.warning("Seleccioná al menos una empresa.")
    st.stop()

ganadora = resumen_f.loc[resumen_f["Retorno_periodo_%"].idxmax()]
perdedora = resumen_f.loc[resumen_f["Retorno_periodo_%"].idxmin()]
mayor_volumen = resumen_f.loc[resumen_f["Volume"].idxmax()]
promedio = resumen_f["Retorno_periodo_%"].mean()

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Activos analizados", len(resumen_f))
m2.metric("Retorno promedio", f"{promedio:+.2f}%")
m3.metric("Líder del período", ganadora["Empresa"], f"{ganadora['Retorno_periodo_%']:+.2f}%")
m4.metric("Mayor caída", perdedora["Empresa"], f"{perdedora['Retorno_periodo_%']:+.2f}%")
m5.metric("Mayor volumen", mayor_volumen["Empresa"], f"{mayor_volumen['Volume']:,.0f}")

tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Visión ejecutiva", "📈 Evolución", "🧭 Riesgo y volumen", "📋 Datos"]
)

with tab1:
    c1, c2 = st.columns([1.4, 1])

    with c1:
        ranking = resumen_f.sort_values("Retorno_periodo_%", ascending=True)
        fig = px.bar(
            ranking,
            x="Retorno_periodo_%",
            y="Empresa",
            orientation="h",
            color="Retorno_periodo_%",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0,
            labels={"Retorno_periodo_%": "Retorno del período (%)", "Empresa": ""},
            title=f"Ranking de rendimiento · {periodo_nombre}",
            hover_data=["Ticker", "Sector", "Close", "Volume"],
        )
        fig.add_vline(x=0, line_width=1)
        fig.update_layout(
            height=660,
            coloraxis_showscale=False,
            margin=dict(l=10, r=10, t=60, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        sector_perf = (
            resumen_f.groupby("Sector", as_index=False)
            .agg(
                Retorno_promedio=("Retorno_periodo_%", "mean"),
                Volumen=("Volume", "sum"),
                Empresas=("Ticker", "count"),
            )
            .sort_values("Retorno_promedio", ascending=False)
        )
        fig_sector = px.treemap(
            sector_perf,
            path=["Sector"],
            values="Volumen",
            color="Retorno_promedio",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0,
            title="Mapa sectorial: tamaño por volumen y color por rendimiento",
            hover_data=["Empresas"],
        )
        fig_sector.update_layout(height=400, margin=dict(l=5, r=5, t=55, b=5))
        st.plotly_chart(fig_sector, use_container_width=True)

        fig_scatter = px.scatter(
            resumen_f,
            x="Volatilidad_20d_%",
            y="Retorno_periodo_%",
            size="Volume",
            color="Sector",
            hover_name="Empresa",
            labels={
                "Volatilidad_20d_%": "Volatilidad anualizada 20d (%)",
                "Retorno_periodo_%": "Retorno del período (%)",
            },
            title="Matriz riesgo–retorno",
        )
        fig_scatter.add_hline(y=0, line_width=1)
        fig_scatter.update_layout(height=350, margin=dict(l=5, r=5, t=55, b=5))
        st.plotly_chart(fig_scatter, use_container_width=True)

with tab2:
    empresas_linea = st.multiselect(
        "Comparar evolución",
        empresas_sel,
        default=empresas_sel[:5],
        key="comparar_evolucion",
    )

    serie = historico_f[historico_f["Empresa"].isin(empresas_linea)]
    fig_line = px.line(
        serie,
        x="Fecha",
        y="Retorno_acumulado_%",
        color="Empresa",
        title="Evolución comparada del retorno acumulado",
        labels={"Retorno_acumulado_%": "Retorno acumulado (%)", "Fecha": ""},
    )
    fig_line.add_hline(y=0, line_width=1)
    fig_line.update_layout(height=520, hovermode="x unified")
    st.plotly_chart(fig_line, use_container_width=True)

    empresa_detalle = st.selectbox(
        "Análisis técnico individual",
        empresas_sel,
        index=0,
    )
    detalle = historico_f[historico_f["Empresa"] == empresa_detalle].sort_values("Fecha")

    fig_candle = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.04,
        row_heights=[0.72, 0.28],
    )
    fig_candle.add_trace(
        go.Candlestick(
            x=detalle["Fecha"],
            open=detalle["Open"],
            high=detalle["High"],
            low=detalle["Low"],
            close=detalle["Close"],
            name="Precio",
        ),
        row=1,
        col=1,
    )
    fig_candle.add_trace(
        go.Scatter(
            x=detalle["Fecha"],
            y=detalle["Media_20"],
            name="Media móvil 20",
            mode="lines",
        ),
        row=1,
        col=1,
    )
    fig_candle.add_trace(
        go.Scatter(
            x=detalle["Fecha"],
            y=detalle["Media_50"],
            name="Media móvil 50",
            mode="lines",
        ),
        row=1,
        col=1,
    )
    fig_candle.add_trace(
        go.Bar(
            x=detalle["Fecha"],
            y=detalle["Volume"],
            name="Volumen",
        ),
        row=2,
        col=1,
    )
    fig_candle.update_layout(
        title=f"{empresa_detalle}: velas, medias móviles y volumen",
        height=720,
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
    )
    st.plotly_chart(fig_candle, use_container_width=True)

with tab3:
    c1, c2 = st.columns(2)

    with c1:
        corr = (
            historico_f.pivot_table(
                index="Fecha",
                columns="Empresa",
                values="Variacion_diaria_%",
            )
            .corr()
        )
        fig_corr = px.imshow(
            corr,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu",
            zmin=-1,
            zmax=1,
            title="Correlación entre acciones",
        )
        fig_corr.update_layout(height=620)
        st.plotly_chart(fig_corr, use_container_width=True)

    with c2:
        volumen_top = resumen_f.nlargest(12, "Volume").sort_values("Volume")
        fig_vol = px.bar(
            volumen_top,
            x="Volume",
            y="Empresa",
            orientation="h",
            color="Retorno_periodo_%",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0,
            title="Liquidez y rendimiento",
            labels={"Volume": "Volumen", "Empresa": ""},
            hover_data=["Sector", "Retorno_periodo_%"],
        )
        fig_vol.update_layout(height=620, coloraxis_showscale=False)
        st.plotly_chart(fig_vol, use_container_width=True)

    volatilidad_hist = (
        historico_f.groupby(["Fecha", "Sector"], as_index=False)["Variacion_diaria_%"]
        .std()
        .rename(columns={"Variacion_diaria_%": "Volatilidad_sector"})
    )
    fig_vol_sector = px.line(
        volatilidad_hist,
        x="Fecha",
        y="Volatilidad_sector",
        color="Sector",
        title="Evolución de la volatilidad diaria por sector",
        labels={"Volatilidad_sector": "Volatilidad diaria (%)", "Fecha": ""},
    )
    fig_vol_sector.update_layout(height=430, hovermode="x unified")
    st.plotly_chart(fig_vol_sector, use_container_width=True)

with tab4:
    columnas = [
        "Fecha", "Ticker", "Empresa", "Sector", "Open", "High", "Low",
        "Close", "Volume", "Variacion_diaria_%",
        "Retorno_acumulado_%", "Volatilidad_20d_%",
    ]
    tabla = historico_f[columnas].sort_values(["Fecha", "Empresa"], ascending=[False, True])
    st.dataframe(tabla, use_container_width=True, hide_index=True, height=600)

    st.download_button(
        "⬇️ Descargar dataset filtrado",
        tabla.to_csv(index=False).encode("utf-8"),
        file_name="argentum_mercado_filtrado.csv",
        mime="text/csv",
    )

st.markdown(
    '<p class="small-note">Fuente: Yahoo Finance. Dashboard de portfolio educativo. '
    'Los datos pueden presentar demoras y no constituyen asesoramiento financiero.</p>',
    unsafe_allow_html=True,
)
