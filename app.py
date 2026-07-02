import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==============================================================================
# 1. CONFIGURACIÓN ESTRUCTURAL DE LA PÁGINA
# ==============================================================================
st.set_page_config(page_title="Control de Extrusión - Planta", layout="wide")

st.title("📊 Sistema de Monitoreo Analítico: Línea de Extrusión")
st.markdown("---")

# ==============================================================================
# 2. PANEL IZQUIERDO: INPUTS INDEPENDIENTES Y DIGITABLES (MODIFICACIÓN TOTAL)
# ==============================================================================
st.sidebar.header("🌾 DOSIFICACIÓN DE MATERIAS PRIMAS")
st.sidebar.markdown("*Digita las cantidades exactas para el lote:*")

# Campos independientes para digitar cada ingrediente de la matriz seca
h_arroz = st.sidebar.number_input("Harina de Arroz (kg)", min_value=0.0, value=35.0, step=1.0)
h_maiz = st.sidebar.number_input("Harina de Maíz (kg)", min_value=0.0, value=30.0, step=1.0)
h_haba = st.sidebar.number_input("Harina de Haba (kg)", min_value=0.0, value=20.0, step=1.0)
h_kiwicha = st.sidebar.number_input("Harina de Kiwicha (kg)", min_value=0.0, value=10.0, step=1.0)
azucar = st.sidebar.number_input("Azúcar Rubia (kg)", min_value=0.0, value=5.0, step=0.5)

# Cálculo automático de la Matriz Seca en función de las entradas digitadas
batch_size = h_arroz + h_maiz + h_haba + h_kiwicha + azucar

st.sidebar.markdown("---")
st.sidebar.header("💧 PARÁMETROS DE HIDRATACIÓN Y CONTROL")

# Conservación intacta del agua añadida y el control de humedad final
agua_adicion = st.sidebar.number_input("Agua de acondicionamiento añadida (L o kg)", min_value=0.0, value=12.0, step=0.5)
humedad_final_pct = st.sidebar.slider("Humedad final del cereal (%)", 1.0, 10.0, 5.0) / 100.0

# ==============================================================================
# 3. ALGORITMO DE BALANCE DE MATERIA OPERACIONAL
# ==============================================================================
total_entrada = batch_size + agua_adicion
solidos_totales = batch_size * 0.88  # Considera 12% de humedad basal promedio en harinas
cereal_producido = solidos_totales / (1.0 - humedad_final_pct) if (1.0 - humedad_final_pct) > 0 else 1.0
materia_evaporada = total_entrada - cereal_producido

# ==============================================================================
# 4. INDICADORES EN TIEMPO REAL (KPIs)
# ==============================================================================
st.header("📈 Balance de Masa del Lote Actual")
col_kpi1, col_kpi2, col_kpi3 = st.columns(3)

with col_kpi1:
    st.metric(label="📥 Matriz Seca Total Calculada", value=f"{batch_size:.2f} kg", delta="Basado en tus ingresos")
with col_kpi2:
    st.metric(label="📦 Cereal Extruido Esperado", value=f"{cereal_producido:.2f} kg")
with col_kpi3:
    st.metric(label="💨 Merma por Evaporación (Agua)", value=f"{materia_evaporada:.2f} kg")

# Gráficos dinámicos del balance
col_g1, col_g2 = st.columns(2)
with col_g1:
    df_ingresos = pd.DataFrame({
        "Componente": ["H. Arroz", "H. Maíz", "H. Haba", "H. Kiwicha", "Azúcar Rubia"],
        "Masa (kg)": [h_arroz, h_maiz, h_haba, h_kiwicha, azucar]
    })
    fig_pie = px.pie(df_ingresos, values="Masa (kg)", names="Componente", hole=0.4, title="Composición de la Matriz Seca")
    st.plotly_chart(fig_pie, use_container_width=True)

with col_g2:
    df_balance = pd.DataFrame({
        "Flujo": ["Entrada Total", "Producto Final", "Agua Evaporada"],
        "Kilogramos": [total_entrada, cereal_producido, materia_evaporada]
    })
    fig_bar = px.bar(df_balance, x="Flujo", y="Kilogramos", color="Flujo", text="Kilogramos")
    fig_bar.update_traces(texttemplate='%{text:.2f} kg', textposition='outside')
    st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("---")

# ==============================================================================
# 5. MONITOREO DE PARÁMETROS DEL EXTRUSOR DE DOBLE TORNILLO (CON RANGOS VISIBLES)
# ==============================================================================
st.header("⚙️ Monitoreo de Parámetros del Extrusor de Doble Tornillo")
st.subheader("🎛️ Consola de Ajuste Operacional y Diagnóstico Reológico")
st.markdown("Ajusta los valores. Si te sales de los rangos óptimos impresos en pantalla, el sistema emitirá el diagnóstico técnico correspondiente.")

# Creación de columnas físicas en el Dashboard para visualización directa
col_z1, col_z2, col_z3 = st.columns(3)

with col_z1:
    st.subheader("🌡️ Control Térmico: Zonas I y II")
    
    # --- ZONA I ---
    st.markdown("#### **Zona I: Precalentamiento / Transporte**")
    st.markdown("**Rango Óptimo de Trabajo:** `20 °C a 80 °C` *(Alimentación e inicio sin gelatinización)*")
    # Límites extendidos (0 a 120) para permitir al usuario probar fallas de rango
    val_zona1 = st.slider("Configurar Temp. Zona I (°C)", min_value=0, max_value=120, value=52, key="z1")
    
    if val_zona1 < 20:
        st.warning("⚠️ **Advertencia Reológica:** Temperatura críticamente baja. Provoca un incremento drástico en la viscosidad del fundido, elevando la fricción interna y exigiendo un torque mecánico excesivo al motor principal.")
    elif val_zona1 > 80:
        st.error("🚨 **Falla Operacional:** Riesgo de gelatinización prematura del almidón de arroz y maíz dentro del canal de alimentación. Esto causará el apelmazamiento de la masa, obstruyendo las espiras y bloqueando el flujo.")
    else:
        st.success("✅ Zona I operando en rango óptimo.")

    st.markdown("---")

    # --- ZONA II ---
    st.markdown("#### **Zona II: Transición / Amasado**")
    st.markdown("**Rango Óptimo de Trabajo:** `50 °C a 130 °C` *(Fase de cizallamiento y plastificación)*")
    val_zona2 = st.slider("Configurar Temp. Zona II (°C)", min_value=10, max_value=170, value=90, key="z2")
    
    if val_zona2 < 50:
        st.warning("⚠️ **Advertencia Reológica:** Energía térmica insuficiente para la plastificación homogénea. Las harinas nativas pasarán sin fundirse adecuadamente, lo que generará grumos duros y una textura arenosa desagradable en el cereal.")
    elif val_zona2 > 130:
        st.error("🚨 **Falla Operacional:** Sobrecalentamiento severo en la etapa de cizallamiento. Provoca la desnaturalización térmica irreversible de las proteínas de la kiwicha y el haba, degradando el valor nutricional del producto.")
    else:
        st.success("✅ Zona II operando en rango óptimo.")

with col_z2:
    st.subheader("🌡️ Control Térmico: Zona III")
    
    # --- ZONA III ---
    st.markdown("#### **Zona III: Cocción Máxima / Matriz**")
    st.markdown("**Rango Óptimo de Trabajo:** `100 °C a 200 °C` *(Zona crítica previa a la expansión)*")
    val_zona3 = st.slider("Configurar Temp. Zona III (°C)", min_value=50, max_value=250, value=156, key="z3")
    
    if val_zona3 < 100:
        st.warning("⚠️ **Advertencia Reológica:** Temperatura por debajo del punto de ebullición del agua bajo presión. La presión de vapor interna previa a la boquilla será baja, impidiendo el 'flash-off' instantáneo. El cereal saldrá duro, denso y sin celdas de aire.")
    elif val_zona3 > 200:
        st.error("🚨 **Falla Operacional:** Destrucción térmica de la matriz macromolecular. Se desencadena una reacción de Maillard descontrolada y dextrinización del almidón, quemando el cereal y generando coloraciones oscuras con sabores amargos.")
    else:
        st.success("✅ Zona III operando en rango óptimo.")

with col_z3:
    st.subheader("⚡ Motores y Variadores (Frecuencias)")
    
    # --- FEEDER ---
    st.markdown("#### **Frecuencia del Dosificador (Feeder)**")
    st.markdown("**Rango Óptimo de Trabajo:** `0.1 Hz a 50 Hz` *(Gobernado por variador estándar)*")
    val_feeder = st.number_input("Ajustar Frecuencia Feeder (Hz)", min_value=0.0, max_value=70.0, value=12.4, step=0.5)
    
    if val_feeder == 0.0:
        st.warning("⚠️ **Advertencia Mecánica:** Dosificador detenido. Trabajar el extrusor en vacío por periodos prolongados genera fricción directa metal-metal destructiva entre los cojinetes y las camisas de los tornillos.")
    elif val_feeder > 50.0:
        st.error("🚨 **Falla Operacional:** Sobrealimentación de la cámara de extrusión que supera la capacidad de arrastre del tornillo. Causará una acumulación masiva y reflujo de harina hacia la tolva, deteniendo el equipo por sobretorque.")
    else:
        st.success("✅ Dosificador operando en rango óptimo.")

    st.markdown("---")

    # --- CUTTER ---
    st.markdown("#### **Frecuencia del Sistema de Corte (Cutter)**")
    st.markdown("**Rango Óptimo de Trabajo:** `0.1 Hz a 60 Hz` *(Control de geometría y densidad)*")
    val_cutter = st.number_input("Ajustar Frecuencia Cutter (Hz)", min_value=0.0, max_value=90.0, value=45.0, step=0.5)
    
    if val_cutter == 0.0:
        st.warning("⚠️ **Advertencia Mecánica:** Cuchillas de corte apagadas. El cereal expandido saldrá de la boquilla como un cordón o soga continua indivisible, inutilizando el formato comercial de pellet.")
    elif val_cutter > 60.0:
        st.error("🚨 **Falla Operacional:** Velocidad de impacto por encima del límite de seguridad mecánica industrial. La velocidad excesiva de las cuchillas triturará y pulverizará la estructura expandida a la salida del dado, elevando las mermas por generación de finos.")
    else:
        st.success("✅ Sistema de corte operando en rango óptimo.")

# ==============================================================================
# 6. RELOJES INDICADORES GRÁFICOS (GAUGES)
# ==============================================================================
st.markdown("---")
st.subheader("📊 Panel de Instrumentación Gráfica (Gauges de Control)")
col_g1, col_g2, col_g3 = st.columns(3)

with col_g1:
    fig_temp = go.Figure()
    fig_temp.add_trace(go.Indicator(
        mode="number+gauge", value=val_zona1, title={'text': "Z-I Precalentamiento (°C)"},
        gauge={'axis': {'range': [0, 120]}, 'bar': {'color': "lightblue"}}, domain={'row': 0, 'column': 0}))
    fig_temp.add_trace(go.Indicator(
        mode="number+gauge", value=val_zona2, title={'text': "Z-II Transición (°C)"},
        gauge={'axis': {'range': [10, 170]}, 'bar': {'color': "orange"}}, domain={'row': 1, 'column': 0}))
    fig_temp.add_trace(go.Indicator(
        mode="number+gauge", value=val_zona3, title={'text': "Z-III Cocción Máxima (°C)"},
        gauge={'axis': {'range': [50, 250]}, 'bar': {'color': "red"}}, domain={'row': 2, 'column': 0}))
    fig_temp.update_layout(grid={'rows': 3, 'columns': 1, 'pattern': "independent"}, height=550)
    st.plotly_chart(fig_temp, use_container_width=True)

with col_g2:
    fig_feeder = go.Figure(go.Indicator(
        mode="gauge+number", value=val_feeder, title={'text': "Velocidad Feeder (Hz)"},
        gauge={'axis': {'range': [0, 70]}, 'steps': [{'range': [0, 50], 'color': "lightgreen"}, {'range': [50, 70], 'color': "lightcoral"}]}
    ))
    fig_feeder.update_layout(height=350)
    st.plotly_chart(fig_feeder, use_container_width=True)

with col_g3:
    fig_cutter = go.Figure(go.Indicator(
        mode="gauge+number", value=val_cutter, title={'text': "Velocidad Cutter (Hz)"},
        gauge={'axis': {'range': [0, 90]}, 'steps': [{'range': [0, 60], 'color': "lightgreen"}, {'range': [60, 90], 'color': "lightcoral"}]}
    ))
    fig_cutter.update_layout(height=350)
    st.plotly_chart(fig_cutter, use_container_width=True)
    