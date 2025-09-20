# app/agents/agent_a.py

import pandas as pd
from sklearn.ensemble import IsolationForest
from typing import List, Dict
import random
import re
from datetime import datetime, timedelta

# In a real app, this data would come from your ERP/database.
def _get_supplier_kpi_data() -> pd.DataFrame:
    """Simulates fetching time-series KPI data for suppliers."""
    data = []
    # Normal data for SUP012
    for i in range(10):
        data.append({'supplier_id': 'SUP012', 'week': i+1, 'defect_rate': round(random.uniform(0.5, 1.5), 2)})
    
    # Normal data for SUP045
    for i in range(10):
        data.append({'supplier_id': 'SUP045', 'week': i+1, 'defect_rate': round(random.uniform(0.8, 2.0), 2)})
        
    # Add an anomaly for SUP045 for the model to find
    data.append({'supplier_id': 'SUP045', 'week': 11, 'defect_rate': 9.5}) # <-- Anomaly
    
    return pd.DataFrame(data)

def _get_contract_data() -> List[Dict]:
    """Simulates fetching supplier contracts from a document store."""
    today = datetime.now()
    exp_date_soon = today + timedelta(days=25)
    exp_date_far = today + timedelta(days=300)
    
    contracts = [
        {
            "supplier_id": "SUP012",
            "text": f"This agreement is valid until the expiration date. Expires on: {exp_date_far.strftime('%Y-%m-%d')}."
        },
        {
            "supplier_id": "SUP045",
            "text": f"Terms and conditions apply. This contract will conclude and must be renewed. Expires on: {exp_date_soon.strftime('%Y-%m-%d')}."
        }
    ]
    return contracts

class SupplierManagementAgent:
    """
    Agent A: Monitors supplier performance and contract compliance.
    """
    def detect_kpi_anomalies(self) -> List[Dict]:
        """Uses an ML model to find suppliers with anomalous performance metrics."""
        kpi_df = _get_supplier_kpi_data()
        
        # We'll use Isolation Forest to find outliers in the defect rate.
        model = IsolationForest(contamination=0.1, random_state=42)
        
        # Reshape data for the model
        features = kpi_df[['defect_rate']]
        kpi_df['anomaly_flag'] = model.fit_predict(features)
        
        anomalies = kpi_df[kpi_df['anomaly_flag'] == -1]
        
        alerts = []
        for _, row in anomalies.iterrows():
            alerts.append({
                "status": "FLAGGED",
                "reason": "KPI Anomaly Detected",
                "supplier_id": row['supplier_id'],
                "details": f"Unusual defect rate of {row['defect_rate']}% in week {row['week']}."
            })
        return alerts

    def analyze_contracts(self) -> List[Dict]:
        """Uses basic NLP (regex) to find expiring contracts."""
        contracts = _get_contract_data()
        alerts = []
        
        for contract in contracts:
            # Use regex to find dates in 'YYYY-MM-DD' format
            match = re.search(r"Expires on: (\d{4}-\d{2}-\d{2})", contract['text'])
            if match:
                expiry_date_str = match.group(1)
                expiry_date = datetime.strptime(expiry_date_str, '%Y-%m-%d')
                
                # Check if the contract expires in the next 90 days
                if expiry_date < (datetime.now() + timedelta(days=90)):
                    days_left = (expiry_date - datetime.now()).days
                    alerts.append({
                        "status": "FLAGGED",
                        "reason": "Contract Expiring Soon",
                        "supplier_id": contract['supplier_id'],
                        "details": f"Contract expires in {days_left} days ({expiry_date_str})."
                    })
        return alerts

    def run_analysis(self) -> List[Dict]:
        """The main method called by the orchestrator."""
        print("Agent A: Running supplier KPI and contract analysis...")
        
        kpi_alerts = self.detect_kpi_anomalies()
        contract_alerts = self.analyze_contracts()
        
        return kpi_alerts + contract_alerts