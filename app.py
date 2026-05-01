import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

st.set_page_config(
    page_title="Dashboard de Inventario",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def generar_datos():
    categorias = ["Electronica", "Ropa", "Alimentos", "Hogar", "Deportes"]
    productos = []
    for i in range(50):
        categoria = random.choice(categorias)
        productos.append({
            "id": i + 1,
            "producto": f"Producto {i+1}",
            "categoria": categoria,
            "precio": round(random.uniform(5, 500), 2),
            "stock": random.randint(0, 200),
            "ventas": random.randint(10, 500),
            "fecha": datetime.now() - timedelta(days=random.randint(0, 365))
        })
    return pd.DataFrame(productos)

df = generar_datos()

st.title("Dashboard de Inventario")
st.markdown("**Desarrollado por Luis Fernando Bravo** | github.com/Luisbravo-TI")
st.divider()

# Filtros
col1, col2 = st.columns(2)
with col1:
    categoria_sel = st.multiselect(
        "Filtrar por categoria",
        options=df["categoria"].unique(),
        default=df["categoria"].unique()
    )
with col2:
    precio_min, precio_max = st.slider(
        "Rango de precio",
        float(df["precio"].min()),
        float(df["precio"].max()),
        (float(df["precio"].min()), float(df["precio"].max()))
    )

df_filtrado = df[
    (df["categoria"].isin(categoria_sel)) &
    (df["precio"] >= precio_min) &
    (df["precio"] <= precio_max)
]

st.divider()

# Metricas
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Productos", len(df_filtrado))
m2.metric("Valor en Stock", f"${(df_filtrado['precio'] * df_filtrado['stock']).sum():,.0f}")
m3.metric("Total Ventas", f"{df_filtrado['ventas'].sum():,}")
m4.metric("Stock Bajo (<10)", len(df_filtrado[df_filtrado["stock"] < 10]))

st.divider()

# Graficos
g1, g2 = st.columns(2)

with g1:
    st.subheader("Ventas por Categoria")
    ventas_cat = df_filtrado.groupby("categoria")["ventas"].sum().reset_index()
    fig1 = px.bar(ventas_cat, x="categoria", y="ventas", color="categoria",
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig1.update_layout(showlegend=False, height=350)
    st.plotly_chart(fig1, use_container_width=True)

with g2:
    st.subheader("Distribucion de Stock por Categoria")
    fig2 = px.pie(df_filtrado, values="stock", names="categoria",
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig2.update_layout(height=350)
    st.plotly_chart(fig2, use_container_width=True)

g3, g4 = st.columns(2)

with g3:
    st.subheader("Precio vs Ventas")
    fig3 = px.scatter(df_filtrado, x="precio", y="ventas", color="categoria",
                      size="stock", hover_data=["producto"],
                      color_discrete_sequence=px.colors.qualitative.Set2)
    fig3.update_layout(height=350)
    st.plotly_chart(fig3, use_container_width=True)

with g4:
    st.subheader("Productos con Stock Critico")
    stock_critico = df_filtrado[df_filtrado["stock"] < 20].sort_values("stock").head(10)
    fig4 = px.bar(stock_critico, x="stock", y="producto", orientation="h",
                  color="stock", color_continuous_scale="RdYlGn")
    fig4.update_layout(height=350)
    st.plotly_chart(fig4, use_container_width=True)

st.divider()
st.subheader("Tabla de Productos")
st.dataframe(
    df_filtrado[["producto", "categoria", "precio", "stock", "ventas"]],
    use_container_width=True,
    hide_index=True
)