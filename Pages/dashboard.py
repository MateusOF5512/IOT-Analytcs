import time
import pandas as pd
from tuya_connector import *
import streamlit as st
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="IOT Analytcs", layout='wide', page_icon='⚡ ', initial_sidebar_state=None)

ACCESS_ID = st.secrets["tuya"]["ACCESS_ID"]
ACCESS_KEY = st.secrets["tuya"]["ACCESS_KEY"]
API_ENDPOINT = st.secrets["tuya"]["API_ENDPOINT"]

openapi = TuyaOpenAPI(API_ENDPOINT, ACCESS_ID, ACCESS_KEY)
openapi.connect()

# Estados da sessão
if "running" not in st.session_state:
    st.session_state.running = True

if "last_values" not in st.session_state:
    st.session_state.last_values = {
        "tensao": None,
        "corrente": None,
        "potencia": None,
        "status": None
    }

def get_data():
    response = openapi.get(
        '/v2.0/cloud/thing/eb99805c0141d8caa3i8zz/shadow/properties',
        dict()
    )

    data = response['result']['properties']
    df = pd.DataFrame(data)

    df = df[df['code'].isin(['cur_current', 'cur_power', 'cur_voltage', 'switch_1'])]

    return df


def atualizar_kpis():
    df = get_data()
    st.session_state.last_values["tensao"] = round(df.loc[df['code']=="cur_voltage", 'value'].values[0] / 10, 2)
    st.session_state.last_values["corrente"] = round(df.loc[df['code']=="cur_current", 'value'].values[0] / 1000, 2)
    st.session_state.last_values["potencia"] = round(df.loc[df['code']=="cur_power", 'value'].values[0] / 10, 2)
    st.session_state.last_values["status"] = "🟢 Online" if df.loc[df['code']=="switch_1", 'value'].values[0] else "🔴 Offline"

# -- Atualiza antes de renderizar header (mantendo lógica)
if st.session_state.running:
    try:
        atualizar_kpis()

    except Exception:
        # se der erro na API, manter valores anteriores e marcar offline
        st.session_state.last_values["status"] = "🔴 Offline"

# Determina se está online (procura "Online" na string de status)
lv = st.session_state.last_values
is_online = False
if lv["status"] is not None and isinstance(lv["status"], str):
    is_online = "Online" in lv["status"]

# header com divider colorido (usando markdown para controle visual)
header_color = "#3CB371" if is_online else "#1E90FF"  # verde / azul
st.markdown(f"""<h1 style="margin:0;padding-bottom:6px;border-bottom:6px solid {header_color};text-align: center;">
⚡ IOT Analytics
</h1>""", unsafe_allow_html=True)

# CSS atualizado
st.markdown("""
<style>
.kpi-card {
    border-radius: 25px;
    padding-top: 15px;
    padding-bottom: 0px;
    padding-left: 0px;
    padding-right: 0px;
    margin: 0px;
    text-align: center; /* Centraliza todo conteúdo */
}

.kpi-title {
    font-size: 22px;
    font-weight: 500;
    color: black;
    padding: 0;
    padding-right: 20px;
    margin: 0px 0px -20px 0px; /* Aproxima do título */
    width: 100%;
    display: block;
}

.kpi-value {
    font-size: 100px;  /* Ajuste para destaque */
    font-weight: 900;
    padding: 0;
    margin: 0px 0 0 0; /* Aproxima do título */
    width: 100%;
    display: block;
}
</style>
""", unsafe_allow_html=True)

with st.container(border=True):
    # mensagem de status dentro do container (success/info)
    if is_online:
        st.success("✅ Monitoramento ONLINE")
    else:
        st.info("🔵 Monitoramento OFFLINE")

    # definir cores dinâmicas
    bg_color = "#CFF7D1" if is_online else "#D6E8FF"
    border_color = "#3CB371" if is_online else "#1E90FF"
    value_color = "#0b7a0b" if is_online else "#0b5bd6"  # cor do texto do valor (verde/azul)

    # garantir que lv possua chaves
    lv = st.session_state.last_values

    col1, col2, col3 = st.columns(3, gap="large")

    # Tensão
    with col1:
        t = lv.get("tensao")
        t_display = f"{t} V" if t is not None else "—"
        st.markdown(f'''
            <div class="kpi-card" style="background-color:{bg_color}; border:3px solid {border_color};">
                <p class="kpi-title">Tensão</p>
                <h2 class="kpi-value" style="color:{value_color}">{t_display}</h2>
            </div>
        ''', unsafe_allow_html=True)

    # Corrente
    with col2:
        c = lv.get("corrente")
        c_display = f"{c} A" if c is not None else "—"
        st.markdown(f'''
            <div class="kpi-card" style="background-color:{bg_color}; border:3px solid {border_color};">
                <p class="kpi-title">Corrente</p>
                <h2 class="kpi-value" style="color:{value_color}">{c_display}</h2>
            </div>
        ''', unsafe_allow_html=True)

    # Potência
    with col3:
        p = lv.get("potencia")
        p_display = f"{p} W" if p is not None else "—"
        st.markdown(f'''
            <div class="kpi-card" style="background-color:{bg_color}; border:3px solid {border_color};">
                <p class="kpi-title">Potência</p>
                <h2 class="kpi-value" style="color:{value_color}">{p_display}</h2>
            </div>
        ''', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_start, col_stop = st.columns(2)
    if col_start.button("▶️ Análise em tempo real", use_container_width=True):
        st.session_state.running = True

    if col_stop.button("⏹️ Parar análise", use_container_width=True):
        st.session_state.running = False

# Atualização automática quando rodando (mantendo lógica)
if st.session_state.running:
    st_autorefresh(interval=5000, key="atualizar_kpis")


