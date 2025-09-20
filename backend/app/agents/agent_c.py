# app/agents/agent_c.py

import pandas as pd
from sklearn.ensemble import IsolationForest
from typing import List, Dict
import random

# In a real app, you would connect to a database. For this demo, we simulate it.
def _get_purchase_order_data() -> pd.DataFrame:
    """Simulates fetching Purchase Order data from a database."""
    pos = [
        {'po_id': 'PO-001', 'supplier_id': 'SUP007', 'amount': 1500.00},
        {'po_id': 'PO-002', 'supplier_id': 'SUP015', 'amount': 850.50},
        {'po_id': 'PO-003', 'supplier_id': 'SUP022', 'amount': 3200.75},
    ]
    return pd.DataFrame(pos)

def _get_invoice_data() -> pd.DataFrame:
    """Simulates fetching a list of recent invoices for fraud detection."""
    invoices = []
    for i in range(50):
        invoices.append({
            'invoice_id': f'INV-{i+1:03d}',
            'po_id': f'PO-{random.randint(1, 50):003d}',
            'supplier_id': f'SUP{random.randint(0, 99):03d}',
            'amount': round(random.uniform(500, 5000), 2),
            'day_of_week': random.randint(0, 6) # 0 for Monday, 6 for Sunday
        })
    
    # Intentionally add some anomalies for the model to find
    invoices.append({'invoice_id': 'INV-ANOM-1', 'po_id': 'PO-099', 'supplier_id': 'SUP088', 'amount': 95000.00, 'day_of_week': 3}) # Unusually high amount
    invoices.append({'invoice_id': 'INV-ANOM-2', 'po_id': 'PO-100', 'supplier_id': 'SUP077', 'amount': 1200.00, 'day_of_week': 6}) # Invoice on a Sunday

    return pd.DataFrame(invoices)


class ProcurementPaymentsAgent:
    """
    Agent C: Validates invoices and detects fraudulent payments.
    """
    def __init__(self):
        # Configure pytesseract (you might need to change this path)
        # import pytesseract
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        self.po_data = _get_purchase_order_data()

    def validate_invoice_with_ocr(self, invoice_image_path: str, po_id: str) -> Dict:
        """
        Simulates using OCR to read an invoice and validate it against a PO.
        In a real app, this would process an actual image file.
        """
        # --- This is a simulation ---
        # In a real scenario, you would use:
        # from PIL import Image
        # text = pytesseract.image_to_string(Image.open(invoice_image_path))
        # And then use NLP/regex to find the amount in the 'text'.
        
        # For our demo, we'll pretend we extracted an amount.
        simulated_extracted_amount = 1650.00 # Pretend OCR found this amount
        
        # Now, validate against the PO data
        po_record = self.po_data[self.po_data['po_id'] == po_id]
        
        if po_record.empty:
            return {"status": "FLAGGED", "reason": f"PO ID '{po_id}' not found."}
        
        expected_amount = po_record.iloc[0]['amount']
        
        if abs(simulated_extracted_amount - expected_amount) > 0.01: # Check for mismatch
            return {
                "status": "FLAGGED",
                "reason": "Invoice amount does not match Purchase Order.",
                "invoice_amount": simulated_extracted_amount,
                "po_amount": expected_amount
            }
        
        return {"status": "OK", "reason": "Invoice amount matches PO."}

    def detect_anomalous_invoices(self) -> List[Dict]:
        """
        Uses an unsupervised ML model to find anomalous (potentially fraudulent) invoices.
        """
        invoices_df = _get_invoice_data()
        
        # 1. Feature Engineering: Create numeric features for the model
        features = invoices_df[['amount', 'day_of_week']].copy()
        features['is_weekend'] = features['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)

        # 2. Train the Anomaly Detection Model
        # IsolationForest is good at finding outliers. 'contamination' is the expected % of outliers.
        model = IsolationForest(contamination=0.05, random_state=42)
        model.fit(features)
        
        # 3. Predict Anomalies
        # The model predicts -1 for anomalies and 1 for normal data points
        predictions = model.predict(features)
        invoices_df['anomaly_flag'] = predictions
        
        flagged_invoices = invoices_df[invoices_df['anomaly_flag'] == -1]
        
        results = []
        for _, row in flagged_invoices.iterrows():
            results.append({
                "status": "FLAGGED",
                "reason": "Potential anomaly detected by ML model.",
                "invoice_id": row['invoice_id'],
                "amount": row['amount']
            })
            
        return results

    def run_analysis(self) -> List[Dict]:
        """The main method called by the orchestrator."""
        print("Agent C: Running invoice validation and fraud detection...")
        
        # Run the OCR validation simulation on a sample case
        ocr_flags = self.validate_invoice_with_ocr(invoice_image_path="dummy_invoice.png", po_id="PO-001")
        
        # Run the ML-based fraud/anomaly detection
        anomaly_flags = self.detect_anomalous_invoices()
        
        # Combine all flags into a single report
        all_flags = [ocr_flags] + anomaly_flags
        
        return all_flags