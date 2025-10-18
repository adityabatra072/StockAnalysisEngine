import yfinance as yf
import pandas as pd
import requests
import config

class DataFetcher:
    """Handles fetching a comprehensive, raw dataset from yfinance and NewsAPI."""

    def _format_dataframe(self, df):
        """Formats a DataFrame into a list of dicts with the date as a key."""
        if df is None or df.empty:
            return []
        df = df.transpose()
        df.reset_index(inplace=True)
        df.rename(columns={'index': 'date'}, inplace=True)
        df['date'] = df['date'].astype(str)
        return df.to_dict(orient='records')

    def search_ticker(self, query):
        """Searches for a stock ticker."""
        # ... (no changes here)
        try:
            url = f"https://query2.finance.yahoo.com/v1/finance/search?q={query}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            quotes = data.get('quotes', [])
            return [{"symbol": q.get('symbol'), "name": q.get('longname', q.get('shortname'))} for q in quotes if q.get('symbol')]
        except Exception as e:
            print(f"Error searching for ticker '{query}': {e}")
            return []

    def fetch_all_data(self, ticker_symbol):
        """Fetches the most comprehensive dataset possible for a ticker."""
        print(f"Fetching comprehensive raw data for {ticker_symbol}...")
        stock = yf.Ticker(ticker_symbol)
        
        profile_info = stock.info
        
        # Ensure we have a valid name for news search, with fallbacks
        company_name_for_news = profile_info.get('longName', profile_info.get('shortName', ticker_symbol))

        # Fetch maximum historical data
        price_history = stock.history(period="max")
        price_history.reset_index(inplace=True)
        price_history['Date'] = price_history['Date'].dt.strftime('%Y-%m-%d')
        
        # Comprehensive Financials (Annual AND Quarterly)
        annual_income = self._format_dataframe(stock.financials)
        annual_balance = self._format_dataframe(stock.balance_sheet)
        annual_cashflow = self._format_dataframe(stock.cashflow)
        quarterly_income = self._format_dataframe(stock.quarterly_financials)
        quarterly_balance = self._format_dataframe(stock.quarterly_balance_sheet)
        quarterly_cashflow = self._format_dataframe(stock.quarterly_cashflow)
        
        news_articles = []
        if config.NEWS_API_KEY:
            try:
                url = (f"https://newsapi.org/v2/everything?q=\"{company_name_for_news}\""
                       f"&apiKey={config.NEWS_API_KEY}&language=en&sortBy=publishedAt&pageSize=30")
                response = requests.get(url)
                response.raise_for_status()
                news_articles = response.json().get('articles', [])
            except Exception as e:
                print(f"Error fetching news for {company_name_for_news}: {e}")
        
        return {
            "profile": profile_info,
            "price_history": price_history.to_dict(orient='records'),
            "financial_statements": {
                "annual_income": annual_income,
                "annual_balance_sheet": annual_balance,
                "annual_cash_flow": annual_cashflow,
                "quarterly_income": quarterly_income,
                "quarterly_balance_sheet": quarterly_balance,
                "quarterly_cash_flow": quarterly_cashflow,
            },
            "news": news_articles
        }

