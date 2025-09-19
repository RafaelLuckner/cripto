# Cripto API

Este projeto fornece uma classe Python para consultar dados de criptomoedas usando a API do CoinGecko, além de funções para análise e visualização dos dados.

## Como usar

### Função utilitária

#### `get_coin_ids()`
Retorna um DataFrame com todos os IDs de moedas disponíveis na CoinGecko.

```python
from cripto import get_coin_ids
ids_df = get_coin_ids()
print(ids_df.head())
```

### Classe principal

#### `Cripto`
Classe para consultar e analisar dados de uma criptomoeda específica.

**Exemplo de uso:**
```python
from cripto import Cripto

# Inicialize a classe com o id da moeda (ex: 'bitcoin')
cripto = Cripto('bitcoin')

# Obtenha dados históricos
df = cripto.get_historical_data(days=30)
print(df.head())

# KPIs principais
kpis = cripto.kpis()
print(kpis)

# Informações básicas da moeda
info = cripto.info()
print(info)

# Plotar gráficos (em Jupyter ou Streamlit)
fig = cripto.plot_historical_trading_volume(days=30)
# No Jupyter: apenas exiba o fig ou use plt.show()
# No Streamlit: st.pyplot(fig)
```

#### Métodos de visualização
- `plot_volume_by_hour(days=None, volume=None)`
- `plot_historical_trading_volume(days=None, volume=None)`
- `plot_historical_price(days=None, price=None)`
- `plot_historical_market_cap(days=None, market_cap=None)`

Todos retornam um objeto `matplotlib.figure.Figure` da moeda no intervalo de tempo especificado, pronto para exibição.

## Observações
- O limite da API do CoinGecko pode ser atingido se fizer muitas requisições em pouco tempo.
- Os gráficos funcionam tanto em Jupyter Notebook quanto em Streamlit.

