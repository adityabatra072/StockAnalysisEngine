import openai
import config

class AIInsights:
    """
    Generates deep, multi-faceted AI analysis using OpenAI's latest models.
    """
    def __init__(self):
        if not config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found in config.py")
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)

    def _get_ai_response(self, prompt, model="gpt-4o-mini"): # Default to the cheaper, faster model
        """Helper function to call the OpenAI API."""
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are an expert financial analyst. Your insights are clear, objective, and strictly for a retail investor. You must provide balanced views and avoid definitive buy/sell commands, instead phrasing suggestions as 'investors might consider...' or 'this could suggest...'."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI API call failed: {e}")
            return f"Error generating AI insight: {e}"

    def generate_overall_summary(self, analysis_data):
        """Generates the main summary, news-driven views, and tips using the flagship model."""
        profile = analysis_data.get('profile', {})
        health = analysis_data.get('financial_health', {})
        sentiment_analysis = analysis_data.get('sentiment_analysis', {})
        
        # Extract news headlines for the prompt
        news_headlines = [article.get('title', '') for article in sentiment_analysis.get('articles', [])]
        news_summary_str = "\n".join(f"- {headline}" for headline in news_headlines if headline)

        company_name = profile.get('name', profile.get('symbol', 'The Company'))
        company_symbol = profile.get('symbol', 'N/A')
        health_reasons = ', '.join(health.get('reasons', ['Data not available']))
        
        summary_prompt = f"""
        Conduct a comprehensive analysis of {company_name} ({company_symbol}) for a retail investor.

        **Core Financial Data:**
        - Sector: {profile.get('sector', 'N/A')}, Industry: {profile.get('industry', 'N/A')}.
        - Key Ratios: P/E: {profile.get('trailingPE', 'N/A')}, P/B: {profile.get('priceToBook', 'N/A')}, D/E: {profile.get('debtToEquity', 'N/A')}.
        - Financial Health Score: {health.get('score', 'N/A')} out of {health.get('max_score', 'N/A')}. Reasons: {health_reasons}.

        **Latest News Headlines:**
        {news_summary_str if news_summary_str else "No recent news available."}

        Based on a synthesis of the **core financial data AND the sentiment from the latest news headlines**, provide the following in three distinct, clearly labeled sections:
        
        1.  **Overall Summary:** A brief paragraph summarizing the company's current situation, integrating financial stability with public perception from the news.
        2.  **Bullish & Bearish Views (News-Driven):**
            * **Bullish View (3 points):** Three bullet points on why an investor might be optimistic. AT LEAST ONE point must be directly inspired by the provided news headlines.
            * **Bearish View (3 points):** Three bullet points on why an investor might be cautious. AT LEAST ONE point must be directly inspired by the provided news headlines.
        3.  **Actionable Quick Tips:** Based on all the above data, provide 2-3 brief, actionable tips for a potential investor (e.g., "Investors might watch for the upcoming earnings report," "The high D/E ratio suggests caution for risk-averse investors," "The recent product launch mentioned in the news could be a key catalyst.").
        """
        # Use the most powerful model for this complex, multi-faceted task
        return self._get_ai_response(summary_prompt, model="gpt-4o")

    def generate_chart_insight(self, chart_title, data_summary):
        """Generates a specific insight for a single chart using the fast, cheap model."""
        prompt = f"""
        In 1-2 concise sentences, explain what this chart means for a retail investor.
        Chart Title: {chart_title}
        Key Data Summary: {data_summary}
        
        Focus on the significance of the trend or data points.
        """
        return self._get_ai_response(prompt) # Uses the default gpt-4o-mini

