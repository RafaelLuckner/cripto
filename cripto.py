import pandas as pd
import requests
from datetime import timedelta
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit

# Função utilitária para pegar IDs das moedas
def get_coin_ids(api_key=None):
    """
    Busca a lista de IDs de criptomoedas na API CoinGecko.
    Retorna:
        pd.DataFrame: DataFrame contendo os IDs, símbolos e nomes das moedas.
    Exceções:
        Exception: Se o limite da API for atingido (código HTTP 429).
    """

    url = "https://api.coingecko.com/api/v3/coins/list"

    if api_key:
        headers = {"x-api-key": api_key}
        response = requests.get(url, headers=headers)
    else:
        response = requests.get(url)
    if response.status_code == 429:
        raise Exception("Limite da API atingido. Tente novamente mais tarde.")

    return pd.DataFrame(response.json())

# Classe para trabalhar com uma moeda específica
class Cripto:
    """
    Classe para coletar e visualizar dados históricos de criptomoedas via CoinGecko API.

    Attributes:
        coin_id (str): ID da moeda no CoinGecko (ex: "bitcoin").
        __api_key (str, optional): Chave da API (privada).
        base_url (str): URL base da API CoinGecko.
        days (int): Número padrão de dias para histórico.
        data (pd.DataFrame): Dados históricos carregados.
        kpis_data (dict): Últimos KPIs calculados da moeda.
    """
    
    def __init__(self, coin_id, api_key=None):
        self.coin_id = coin_id
        self.__api_key = api_key
        self.base_url = "https://api.coingecko.com/api/v3"
        self.days = 14  # Padrão de dias para histórico
        self.data = self.get_historical_data(days=7)
        self.kpis_data = self.kpis()

    def get_historical_data(self, vs_currency="usd", days=None):
        """ 
        Retorna dados históricos de mercado para uma criptomoeda específica por uma quantidade de dias.
        
        Parâmetros:
            vs_currency (str): Moeda de comparação (padrão "usd").
            days (int, opcional): Número de dias de dados históricos para buscar. Máximo permitido pela API é 90 dias.
                Se não informado, usa o atributo 'days' do objeto.
        Retorna:
            pandas.DataFrame: DataFrame com preço, market cap e volume total indexados por timestamp.
        Exceções:
            Exception: Se o limite da API for atingido (HTTP 429).
        Observações:
            - Se 'days' for maior que 90, será limitado a 90 devido à restrição da API.
            - Se o valor de 'days' for igual ao atributo atual, retorna os dados já armazenados.
        """

        if days is None:
            days = self.days
        if days > 90:
            days = 90

        if days != self.days:
            url = f"{self.base_url}/coins/{self.coin_id}/market_chart"
            params = {"vs_currency": vs_currency, "days": days}

            headers = {}
            if self.__api_key:  # se a API key foi fornecida
                headers["x-api-key"] = self.__api_key 

            response = requests.get(url, params=params, headers=headers)
            if response.status_code == 429:
                raise Exception("Limite da API atingido. Tente novamente mais tarde.")
            
            data = response.json()
            df = pd.DataFrame({
                "timestamp": [item[0] for item in data["prices"]],
                "price": [item[1] for item in data["prices"]],
                "market_cap": [item[1] for item in data["market_caps"]],
                "total_volume": [item[1] for item in data["total_volumes"]]
            })

            df["timestamp"] = pd.to_datetime(df["timestamp"], unit='ms')
            df.set_index('timestamp', inplace=True)

            self.data = df
            self.days = days
        else:
            df = self.data

        return df

    def kpis(self):
        """
        Retorna os principais indicadores (KPIs) da moeda com base nos dados históricos.

        Returns:
            dict: Um dicionário contendo os seguintes indicadores:
                - "Preço Atual": Preço mais recente da moeda.
                - "Preço Máximo (últimos 7 dias)": Maior preço registrado nos últimos 7 dias.
                - "Preço Mínimo (últimos 7 dias)": Menor preço registrado nos últimos 7 dias.
                - "Market Cap Atual": Valor de mercado mais recente da moeda (arredondado).
                - "Volume Atual": Volume de negociação mais recente (arredondado).
                - "Volume Médio (últimos 7 dias)": Média do volume de negociação por hora nos últimos 7 dias (arredondado).
        """
        df = self.get_historical_data(days=self.days)
        kpis = {
            "Preço Atual": df.iloc[-1]['price'],
            "Preço Máximo (últimos 7 dias)": df['price'][-2016:].max(),
            "Preço Mínimo (últimos 7 dias)": df['price'][-2016:].min(),
            "Market Cap Atual": round(df.iloc[-1]['market_cap']),
            "Volume Atual": round(df.iloc[-1]['total_volume']),
            "Volume Médio por Hora (últimos 7 dias)": round(df['total_volume'][-2016:].mean())
        }
        return kpis

    def info(self):
        """
        Retorna informações básicas da moeda consultando a API.
        
        Returns:
            dict: Informações básicas da moeda obtidas da API.

        Raises:
            Exception: Se o limite da API for atingido (status code 429).
        """
        url = f"{self.base_url}/coins/{self.coin_id}"
        response = requests.get(url)
        if response.status_code == 429:
            raise Exception("Limite da API atingido. Tente novamente mais tarde.")

        return response.json()


    def plot_volume_by_hour(self, days=None, volume=None):
        """
        Plota um gráfico de barras do volume médio de negociação por hora para a quantidade de dias especificada.

        Parâmetros:
            days (int, opcional): Número de dias para incluir na análise. Se None, usa o valor padrão da instância.
            volume (pd.DataFrame, opcional): Dados de volume já calculados. Se None, obtém os dados históricos usando `get_historical_data`.

        Retorna:
            matplotlib.figure.Figure: O objeto Figure do matplotlib contendo o gráfico de barras.

        Notas:
            - O eixo x representa a hora do dia (0-23).
            - O eixo y mostra o volume médio de negociação para cada hora.
            - Utiliza Seaborn para a plotagem.
        """
        if days is None:
            days = self.days
        if volume is None:
            data = self.get_historical_data(days=days)
            volumes = data[['total_volume']].copy()

        volumes['hr'] = volumes.index.hour
        volume_por_hora = volumes.groupby(by=['hr']).mean()

        fig, ax = plt.subplots()
        sns.barplot(data=volume_por_hora, x=volume_por_hora.index, y="total_volume", ax=ax, color='blue')
        ax.set_title(f"Volume de Negociação do {self.coin_id.capitalize()} por Hora (Média dos Últimos {days} Dias)")
        ax.set_xlabel("Hora do dia")
        ax.set_ylabel("Volume médio")
        plt.xticks(rotation=25)
        return fig

    def plot_historical_trading_volume(self, days=None, volume=None):
        """
        Plota o volume histórico de negociação para a criptomoeda especificada ao longo de um determinado número de dias.

        Parâmetros:
            days (int, opcional): Número de dias para buscar o histórico. Se None, usa o valor padrão da instância.
            volume (pd.DataFrame, opcional): Dados de volume já obtidos. Se None, busca os dados usando `get_historical_data`.

        Retorna:
            matplotlib.figure.Figure: O objeto Figure do matplotlib contendo o gráfico de volume de negociação.

        """
        if days is None:
            days = self.days

        if volume is None:
            data = self.get_historical_data(days=days)
            volumes = data[['total_volume']].copy()

        fig, ax = plt.subplots()
        ax.plot(volumes.index, volumes['total_volume'], label='Volume de Negociação', color='blue')
        ax.set_title(f"Volume de Negociação do {self.coin_id.capitalize()} (Últimos {days} Dias)")
        ax.set_xlabel("Data")
        ax.set_ylabel("Volume")
        plt.xticks(rotation=25)
        return fig


    def plot_historical_price(self, days=None, price=None):
        """
        Plota um gráfico de linha com o histórico de preços da criptomoeda.

        Parâmetros:
            days (int, opcional): Número de dias para buscar o histórico. Se None, usa o valor padrão da instância.
            price (pd.DataFrame, opcional): DataFrame contendo os dados de preço. Se None, busca usando `get_historical_data`.

        Retorna:
            matplotlib.figure.Figure: O objeto Figure do matplotlib com o gráfico de preços.
        """
        if days is None:
            days = self.days
        if price is None:
            data = self.get_historical_data(days=days)
            prices = data[['price']].copy()

        fig, ax = plt.subplots()
        ax.plot(prices.index, prices['price'], label='Preço', color='green')
        ax.set_title(f"Preço do {self.coin_id.capitalize()} (Últimos {days} Dias)")
        ax.set_xlabel("Data")
        ax.set_ylabel("Preço (USD)")
        plt.xticks(rotation=25)
        return fig


    def plot_historical_market_cap(self, days=None, market_cap=None):
        """
        Plota um gráfico de linha com o histórico de capitalização de mercado da criptomoeda.

        Parâmetros:
            days (int, opcional): Número de dias para buscar o histórico. Se None, usa o valor padrão da instância.
            market_cap (pd.DataFrame, opcional): DataFrame contendo os dados de market cap. Se None, busca usando `get_historical_data`.

        Retorna:
            matplotlib.figure.Figure: O objeto Figure do matplotlib com o gráfico de capitalização de mercado.
        """
        if days is None:
            days = self.days
        if market_cap is None:
            data = self.get_historical_data(days=days)
            market_cap = data[['market_cap']].copy()

        fig, ax = plt.subplots()
        ax.plot(market_cap.index, market_cap['market_cap'], label='Market Cap', color='orange')
        ax.set_title(f"Market Cap do {self.coin_id.capitalize()} (Últimos {self.days} Dias)")
        ax.set_xlabel("Data")
        ax.set_ylabel("Market Cap (USD)")
        plt.xticks(rotation=25)
        return fig
    




# Exemplo de uso
if __name__ == "__main__":

    cripto = Cripto("bitcoin")
    print(cripto.get_historical_data(days=30).head())
