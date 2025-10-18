from flask import Flask, render_template, jsonify, request, redirect, url_for
from modules.data_fetcher import DataFetcher
from modules.analysis_engine import AnalysisEngine
from modules.predictive_modeling import PredictiveModeler
from modules.ai_insights import AIInsights
from modules.json_cleaner import JSONCleaner
import json
import traceback
import pandas as pd
import os
from datetime import datetime

# --- Configuration & Initialization ---
CACHE_DIR = "cache"
if not os.path.exists(CACHE_DIR): os.makedirs(CACHE_DIR)
app = Flask(__name__)

fetcher, analyzer, modeler, ai_analyzer, cleaner = DataFetcher(), AnalysisEngine(), PredictiveModeler(), AIInsights(), JSONCleaner()

# --- Routes ---
@app.route('/')
def prompt_page():
    """Serves the main search/prompt page."""
    return render_template('prompt.html')

@app.route('/dashboard')
def dashboard_page():
    """Serves the dashboard page. Data is fetched by JS on the client-side."""
    return render_template('dashboard.html')

@app.route('/search_ticker')
def search_ticker_endpoint():
    # ... (no changes here)
    query = request.args.get('query', '')
    if not query: return jsonify({"error": "A query is required."}), 400
    try:
        return jsonify(fetcher.search_ticker(query) or [])
    except Exception as e:
        return jsonify({"error": f"Search error: {e}"}), 500

@app.route('/get_stock_data')
def get_stock_data_endpoint():
    ticker = request.args.get('ticker', '')
    force_refresh = request.args.get('force_refresh', 'false').lower() == 'true'
    if not ticker: return jsonify({"error": "A ticker is required."}), 400
    
    cache_path = os.path.join(CACHE_DIR, f"{ticker}.json")

    if not force_refresh and os.path.exists(cache_path):
        print(f"Cache hit for {ticker}.")
        try:
            with open(cache_path, 'r') as f: return jsonify(json.load(f))
        except Exception as e:
            print(f"Corrupt cache for {ticker}: {e}")

    print(f"Cache miss or force refresh for {ticker}. Performing full analysis.")
    try:
        raw_data = fetcher.fetch_all_data(ticker)
        analysis_results = analyzer.analyze_all(raw_data)
        
        # Add prediction
        price_history_df = pd.DataFrame(analysis_results['technical_analysis'])
        if not price_history_df.empty and len(price_history_df) > 50:
            analysis_results['prediction'] = modeler.generate_forecast(price_history_df)
        else:
            analysis_results['prediction'] = {'error': 'Not enough data for forecast.'}
        
        # Add AI Insights
        print(f"Generating AI insights for {ticker}...")
        analysis_results['ai_insights'] = {
            'overall_summary': ai_analyzer.generate_overall_summary(analysis_results),
            'price_chart': ai_analyzer.generate_chart_insight("Price Chart", "Analysis of historical price, volume, and key technical indicators like SMA and RSI."),
            'financials_chart': ai_analyzer.generate_chart_insight("Financials Chart", "Analysis of quarterly revenue, income, assets, and cash flow trends.")
        }
        
        analysis_results['last_updated'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")

        # Final, crucial cleaning step
        cleaned_results = cleaner.clean(analysis_results)

        with open(cache_path, 'w') as f:
            json.dump(cleaned_results, f)
        
        print("Full analysis complete, cleaned, and cached.")
        return jsonify(cleaned_results)
        
    except Exception as e:
        tb_str = traceback.format_exc()
        print(f"CRITICAL ERROR for {ticker}:\n{tb_str}")
        return jsonify({"error": f"A critical server error occurred: {e}"}), 500

if __name__ == '__main__':
    app.run(debug=True)

