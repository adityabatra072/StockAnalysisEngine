import pandas as pd
import ta
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

class AnalysisEngine:
    """
    Performs all data transformations and calculations, such as technical analysis,
    sentiment scoring, and financial health assessment.
    """

    def _calculate_technical_indicators(self, price_df):
        """Calculates SMAs, RSI, etc., and returns the raw DataFrame."""
        if not isinstance(price_df, pd.DataFrame) or price_df.empty:
            return pd.DataFrame()
        
        for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
            if col in price_df.columns:
                price_df[col] = pd.to_numeric(price_df[col], errors='coerce')

        # Use ta to add indicators, filling NaN values which can occur at the start of the series
        df_ta = ta.add_all_ta_features(
            price_df, open="Open", high="High", low="Low", close="Close", volume="Volume", fillna=True
        )

        df_ta.rename(columns={
            'trend_sma_fast': 'SMA_50',
            'trend_sma_slow': 'SMA_200',
            'momentum_rsi': 'RSI'
        }, inplace=True)
        
        final_cols = [col for col in ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'SMA_50', 'SMA_200', 'RSI'] if col in df_ta.columns]
        
        return df_ta[final_cols]

    def _analyze_sentiment(self, articles):
        """Analyzes sentiment of news articles using VADER."""
        analyzer = SentimentIntensityAnalyzer()
        if not articles:
            return {"overall_score": 0, "articles": []}

        analyzed_articles = []
        total_score = 0
        for article in articles:
            if article and 'title' in article and article['title']:
                sentiment = analyzer.polarity_scores(article['title'])
                article['sentiment'] = sentiment
                total_score += sentiment['compound']
                analyzed_articles.append(article)
        
        overall_score = total_score / len(analyzed_articles) if analyzed_articles else 0
        return {"overall_score": overall_score, "articles": analyzed_articles}

    def _calculate_financial_health(self, profile_data):
        """Calculates a proprietary financial health score."""
        score = 0
        max_score = 4
        reasons = []

        pe = profile_data.get('trailingPE')
        if pe is not None:
            if 0 < pe < 15:
                score += 1; reasons.append("Potentially undervalued (Low P/E Ratio)")
            else: reasons.append("Fairly to fully valued (Moderate to High P/E)")
        
        de = profile_data.get('debtToEquity')
        if de is not None:
            if de < 1.0:
                score += 1; reasons.append("Low debt level (Good D/E Ratio)")
            else: reasons.append("High debt level (High D/E Ratio)")
        
        roe = profile_data.get('returnOnEquity')
        if roe is not None:
            if roe > 0.15:
                score += 1; reasons.append("Strong profitability (High ROE)")
            else: reasons.append("Moderate or low profitability (Low ROE)")
                
        pm = profile_data.get('profitMargins')
        if pm is not None:
            if pm > 0.10:
                score += 1; reasons.append("Healthy profit margins")
            else: reasons.append("Thin profit margins")

        return {"score": score, "max_score": max_score, "reasons": reasons}

    def analyze_all(self, raw_data):
        """Runs all analysis functions and aggregates the results."""
        print(f"Analyzing data for {raw_data.get('profile', {}).get('symbol', 'N/A')}...")
        
        price_df = pd.DataFrame(raw_data.get('price_history', []))
        
        technical_analysis = self._calculate_technical_indicators(price_df)
        sentiment_analysis = self._analyze_sentiment(raw_data.get('news', []))
        financial_health = self._calculate_financial_health(raw_data.get('profile', {}))

        print("Data processing complete.")
        return {
            "profile": raw_data.get('profile'),
            "financial_statements": raw_data.get('financial_statements'),
            "technical_analysis": technical_analysis.to_dict(orient='records'),
            "sentiment_analysis": sentiment_analysis,
            "financial_health": financial_health
        }

