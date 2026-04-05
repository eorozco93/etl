import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. CONFIGURACIÓN DEL DASHBOARD
# ==========================================
st.set_page_config(page_title="Dashboard Comercial", page_icon="📈", layout="wide")
st.title("📊 Dashboard Analítico: Rendimiento Anual y Clientes")

# ==========================================
# 2. CARGA DE DATOS
# ==========================================
@st.cache_data
def cargar_datos():
    return pd.read_excel('/Users/edisonorozco/Library/Mobile Documents/com~apple~CloudDocs/Maestria/ETL/Proyecto Curso/Datasets/Vtas_Final.xlsx')

df = cargar_datos()

# ==========================================
# 3. BARRA LATERAL (FILTROS EN CASCADA)
# ==========================================
st.sidebar.header("Filtros Globales")

anios_disponibles = sorted(df['AÑO'].unique())
anios_seleccionados = st.sidebar.multiselect("1. Selecciona el Año", anios_disponibles, default=anios_disponibles)

deptos_disponibles = sorted(df['ID_DEPARTAMENTO'].unique())
deptos_seleccionados = st.sidebar.multiselect("2. Selecciona el Departamento", deptos_disponibles, default=deptos_disponibles)

clientes_disponibles = sorted(df['ID_CLIENTE'].unique())
clientes_seleccionados = st.sidebar.multiselect("3. Selecciona el Cliente", clientes_disponibles, default=clientes_disponibles)

# APLICACIÓN DE LA CASCADA DE FILTROS
df_filtrado = df[df['AÑO'].isin(anios_seleccionados)]
if deptos_seleccionados: 
    df_filtrado = df_filtrado[df_filtrado['ID_DEPARTAMENTO'].isin(deptos_seleccionados)]
if clientes_seleccionados:
    df_filtrado = df_filtrado[df_filtrado['ID_CLIENTE'].isin(clientes_seleccionados)]

# ==========================================
# 4. KPIs (INDICADORES CLAVE)
# ==========================================
st.markdown("### Resumen Financiero y Operativo")
kpi1, kpi2, kpi3 = st.columns(3)

ingresos_totales = df_filtrado['TOTAL_VAL'].sum()
unidades_totales = df_filtrado['TOTAL_UND'].sum()
ticket_prom = ingresos_totales / unidades_totales if unidades_totales > 0 else 0

kpi1.metric("Ingresos Totales", f"${ingresos_totales:,.0f}")
kpi2.metric("Unidades Vendidas", f"{unidades_totales:,.0f}")
kpi3.metric("Ticket Promedio", f"${ticket_prom:,.2f}")

st.divider()

# ==========================================
# 5. FILA DE GRÁFICOS 1: TENDENCIAS TEMPORALES
# ==========================================
col_graf1, col_graf2 = st.columns(2)
meses_nombres = ['ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO', 'JULIO', 'AGOSTO', 'SEPTIEMBRE', 'OCTUBRE', 'NOVIEMBRE', 'DICIEMBRE']

with col_graf1:
    st.subheader("Tendencia de Ingresos por Mes")
    columnas_val = [f"{m}_VAL" for m in meses_nombres]
    columnas_val_existentes = [col for col in columnas_val if col in df_filtrado.columns]
    
    if columnas_val_existentes:
        tendencia_v = df_filtrado[columnas_val_existentes].sum().reset_index()
        tendencia_v.columns = ['Mes', 'Ingresos']
        tendencia_v['Mes'] = tendencia_v['Mes'].str.replace('_VAL', '')
        
        fig_linea = px.line(tendencia_v, x='Mes', y='Ingresos', markers=True)
        st.plotly_chart(fig_linea, use_container_width=True)

with col_graf2:
    st.subheader("Unidades Vendidas por Mes") # ¡NUEVO GRÁFICO!
    columnas_und = [f"{m}_UND" for m in meses_nombres]
    columnas_und_existentes = [col for col in columnas_und if col in df_filtrado.columns]
    
    if columnas_und_existentes:
        tendencia_u = df_filtrado[columnas_und_existentes].sum().reset_index()
        tendencia_u.columns = ['Mes', 'Unidades']
        tendencia_u['Mes'] = tendencia_u['Mes'].str.replace('_UND', '')
        
        # Usamos un gráfico de barras para diferenciar del de ingresos, con un color distinto
        fig_bar_u = px.bar(
            tendencia_u, 
            x='Mes', 
            y='Unidades', 
            text_auto='.2s',
            color_discrete_sequence=['#2CA02C'] # Color verde para resaltar operaciones
        )
        st.plotly_chart(fig_bar_u, use_container_width=True)

st.divider()

# ==========================================
# 6. FILA DE GRÁFICOS 2: RANKINGS (TOPS)
# ==========================================
col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    st.subheader("Top Departamentos por Unidades")
    top_deptos = df_filtrado.groupby('ID_DEPARTAMENTO')['TOTAL_UND'].sum().nlargest(5).reset_index()
    top_deptos['ID_DEPARTAMENTO'] = top_deptos['ID_DEPARTAMENTO'].astype(str)
    
    fig_barras_d = px.bar(top_deptos, x='TOTAL_UND', y='ID_DEPARTAMENTO', orientation='h',
                        labels={'TOTAL_UND': 'Unidades', 'ID_DEPARTAMENTO': 'Depto'})
    fig_barras_d.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_barras_d, use_container_width=True)

with col_graf4:
    st.subheader("🏆 Top 10 Clientes por Ingresos Generados")

    # SEGURIDAD: Nos aseguramos de que 'TOTAL_VAL' sea numérico por si Excel lo leyó como texto
    df_filtrado['TOTAL_VAL'] = pd.to_numeric(df_filtrado['TOTAL_VAL'], errors='coerce').fillna(0)

    # Agrupamos
    top_clientes = df_filtrado.groupby('ID_CLIENTE')['TOTAL_VAL'].sum().nlargest(10).reset_index()

    # Verificación para el usuario si no hay datos
    if top_clientes.empty or top_clientes['TOTAL_VAL'].sum() == 0:
        st.warning("⚠️ No se encontraron ventas para los criterios seleccionados. Revisa los filtros laterales.")
        # Línea de diagnóstico opcional (puedes borrarla después de probar)
        # st.write("Datos actuales filtrados:", df_filtrado.head()) 
    else:
        # Convertimos ID a texto para evitar que Plotly cree un eje numérico vacío
        top_clientes['ID_CLIENTE'] = top_clientes['ID_CLIENTE'].astype(str)

        fig_clientes = px.bar(
            top_clientes, 
            x='ID_CLIENTE', 
            y='TOTAL_VAL',
            text_auto='.2s', 
            labels={'ID_CLIENTE': 'ID Cliente', 'TOTAL_VAL': 'Ingresos ($)'},
            color='TOTAL_VAL', 
            color_continuous_scale='Blues'
        )
        fig_clientes.update_layout(coloraxis_showscale=False) 
        st.plotly_chart(fig_clientes, use_container_width=True)