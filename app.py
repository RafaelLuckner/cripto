import streamlit as st
from cripto import Cripto, get_coin_ids

st.set_page_config(page_title="Cripto Dashboard")

try:
    API_KEY = st.secrets["API_KEY"] 

except KeyError:
    API_KEY = None
    
st.title("Cripto Dashboard")

days = st.sidebar.selectbox('Selecione o período de dias para o histórico:', options=[7, 14, 30, 60, 90], index=0, key="days")

# Cache para IDs das moedas (atualiza a cada hora)
@st.cache_data(ttl=3600)
def coin_ids():
    return get_coin_ids()


# Obter IDs das moedas
df_coins = coin_ids()
coin_id = st.selectbox("Selecione a moeda:", options=df_coins['id'].values, index=0, key="coin_id")

# Cache para a classe Cripto (só atualiza se o coin_id mudar)
@st.cache_resource
def load_cripto(coin_id):
    return Cripto(coin_id, api_key=API_KEY)

# Criando classe Cripto baseado no ID da moeda (cacheado)
cripto = load_cripto(coin_id)



col1, col2, col3 = st.columns(3)
kpis = cripto.kpis()
with col1:
    st.metric(label="Preço Atual (USD)", value=(f"${kpis['Preço Atual']:,.7f}" if kpis['Preço Atual'] < 1 else f"${kpis['Preço Atual']:,.2f}"))
with col2:
    if kpis['Market Cap Atual'] > 1e9:
        st.metric(label="Market Cap (Milhões)", value=f"${kpis['Market Cap Atual']/1e6:,.0f}")
    else:
        st.metric(label="Market Cap ", value=f"${kpis['Market Cap Atual']:,.0f}")
with col3:
    st.metric(label="Volume Médio por Hora (7 dias)", value=f"${kpis['Volume Médio por Hora (últimos 7 dias)']:,.0f}")
    pass

tab_info, tab_preco, tab_market_cap, tab_volume, tab_volume_por_hora, tab_dados = st.tabs(["Info", "Histórico Preço",
                                                                                "Histórico Market Cap", "Histórico Volume",
                                                                                  "Volume por Hora", "Dados"])


@st.cache_resource
def coin_info(coin_id):
    return cripto.info()

with tab_info:
    st.write(coin_info(coin_id)['description']['en'])

with tab_preco:
    st.pyplot(cripto.plot_historical_price(days=days))

with tab_market_cap:
    st.pyplot(cripto.plot_historical_market_cap(days=days))

with tab_volume:
    st.pyplot(cripto.plot_historical_trading_volume(days=days))

with tab_volume_por_hora:
    st.pyplot(cripto.plot_volume_by_hour(days=days))

with tab_dados:
    st.dataframe(cripto.get_historical_data(days=days))



st.markdown("---")