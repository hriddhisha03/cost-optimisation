# app/agents/agent_b.py

import pandas as pd
from prophet import Prophet
from typing import Dict
from datetime import date, timedelta
import numpy as np  # <--- 1. ADD THIS IMPORT

def _get_historical_price_data() -> pd.DataFrame:
    """Simulates fetching historical price data for a raw material."""
    dates = pd.date_range(end=date.today(), periods=365 * 3, freq='D')
    
    # 2. CORRECT THE LINE BELOW
    # Change pd.np.sin to np.sin and pd.np.pi to np.pi
    price = 500 + (dates.dayofyear * 0.1) + \
            (dates.dayofweek * 5) + \
            (pd.Series(dates.dayofyear).apply(lambda d: 50 * (1 + np.sin(d / 365 * 2 * np.pi)))) + \
            np.random.randn(len(dates)) * 10

    df = pd.DataFrame({'ds': dates, 'y': price})
    return df

# ... rest of the file is the same

class ContractsOperationsAgent:
    """
    Agent B: Predicts material trends and simulates negotiation.
    """
    def predict_future_prices(self, price_data: pd.DataFrame) -> float:
        """Uses Prophet to forecast future prices."""
        # Initialize and fit the model
        model = Prophet(yearly_seasonality=True, weekly_seasonality=True, daily_seasonality=False)
        model.fit(price_data)
        
        # Create a dataframe for future predictions (e.g., 90 days out)
        future = model.make_future_dataframe(periods=90)
        forecast = model.predict(future)
        
        # Get the forecast for 30 days from now
        future_date = date.today() + timedelta(days=30)
        predicted_price = forecast[forecast['ds'] == pd.to_datetime(future_date)]['yhat'].values[0]
        
        return round(predicted_price, 2)

    def simulate_negotiation(self, price_forecast: float) -> Dict:
        """Simulates a rule-based negotiation based on the forecast."""
        current_market_price = price_forecast * 1.08 # Assume market is 8% above forecast
        target_price = price_forecast * 0.98 # Target is 2% below forecast
        
        initial_offer = current_market_price * 0.90 # Start by offering 10% below market
        
        # Simulate a simple negotiation
        if initial_offer < target_price:
            final_price = (initial_offer + target_price) / 2
            outcome = "Negotiation successful."
        else:
            final_price = target_price
            outcome = "Negotiation challenging, settled at target price."
            
        return {
            "outcome": outcome,
            "forecasted_price_in_30_days": price_forecast,
            "target_price": round(target_price, 2),
            "negotiated_price": round(final_price, 2),
            "savings_vs_market": round(current_market_price - final_price, 2)
        }

    def run_analysis(self) -> Dict:
        """The main method called by the orchestrator."""
        print("Agent B: Predicting raw material trends and simulating negotiation...")
        
        historical_data = _get_historical_price_data()
        price_forecast = self.predict_future_prices(historical_data)
        negotiation_summary = self.simulate_negotiation(price_forecast)
        
        return negotiation_summary