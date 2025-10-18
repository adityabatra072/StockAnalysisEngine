# modules/predictive_modeling.py
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
import warnings

# Suppress warnings from statsmodels
warnings.filterwarnings("ignore")

class PredictiveModeler:
    """
    Handles time-series forecasting for stock prices.
    """
    def generate_forecast(self, price_history_df):
        """
        Generates a 30-day stock price forecast using an ARIMA model.
        
        Args:
            price_history_df (pd.DataFrame): DataFrame with 'Date' and 'Close' columns.
            
        Returns:
            dict: A dictionary containing historical data and forecasted data.
        """
        try:
            df = price_history_df[['Date', 'Close']].copy()
            df['Date'] = pd.to_datetime(df['Date'])
            df.set_index('Date', inplace=True)
            
            # Use the last 2 years of data for modeling to keep it fast
            model_data = df['Close'].asfreq('B').fillna(method='ffill').tail(500)

            # Fit a simple ARIMA model. The order (p,d,q) is a common starting point.
            model = ARIMA(model_data, order=(5, 1, 0))
            model_fit = model.fit()
            
            # Forecast the next 30 business days
            forecast = model_fit.forecast(steps=30)
            
            # Prepare data for charting
            forecast_dates = pd.to_datetime(pd.date_range(start=model_data.index[-1] + pd.Timedelta(days=1), periods=30, freq='B'))
            
            result = {
                'history_dates': model_data.index.strftime('%Y-%m-%d').tolist(),
                'history_prices': model_data.values.tolist(),
                'forecast_dates': forecast_dates.strftime('%Y-%m-%d').tolist(),
                'forecast_prices': forecast.values.tolist()
            }
            return result
        except Exception as e:
            print(f"Error during prediction: {e}")
            # Return a structure that won't break the frontend
            return {
                'history_dates': [], 'history_prices': [],
                'forecast_dates': [], 'forecast_prices': [],
                'error': str(e)
            }
