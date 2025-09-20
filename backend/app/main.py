# app/main.py (Simplified Version)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import traceback # <--- ADD THIS LINE

# CORRECT
from app.database import init_databases, create_sample_data, create_neo4j_sample_data# Import only what we need for the core analysis
from app.agents.agent_d import SpendAnalysisAgent

# --- 1. Setup the App and the Agent ---
app = FastAPI(
    title='Procurement Spend Analysis API',
    description='An API to run Spend Analysis using Agent D.'
)

# Initialize the one agent we are focusing on
agent_d = SpendAnalysisAgent()

# Standard CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for simplicity
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 2. Basic API Endpoints ---

@app.get('/', include_in_schema=False)
def root():
    """Redirects the root URL to the API documentation."""
    return RedirectResponse(url='/docs')

@app.get('/health')
def health():
    """A simple health check endpoint."""
    return {'status': 'ok', 'agent_status': 'ready'}

@app.post('/initialize-data')
def initialize_data():
    """
    Initializes databases and populates them with fresh sample data.
    Run this once before performing an analysis.
    """
    try:
        init_databases()
        create_sample_data()
        create_neo4j_sample_data()
        return {"status": "success", "message": "Databases initialized with sample data."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database initialization failed: {e}")

# --- 3. Core Analysis Endpoints (Powered by Agent D) ---

@app.get('/summary')
def get_dynamic_summary():
    """
    Provides a high-level, DYNAMIC summary of the spend analysis.
    This runs the agent to get live results.
    """
    try:
        report = agent_d.generate_spend_analysis_report()
        summary = report.get("summary", {})
        
        # Convert savings to crores for the summary
        savings_cr = summary.get("consolidation_savings", 0) / 10_000_000
        
        return {
            "total_spend_analyzed": summary.get("total_spend"),
            "total_potential_savings": summary.get("consolidation_savings"),
            "potential_savings_in_crores": round(savings_cr, 2),
            "maverick_spend_detected": summary.get("maverick_spend"),
            "suppliers_analyzed": summary.get("total_suppliers")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate summary: {e}")

import traceback # <--- ADD THIS LINE

# ... (other code)

@app.get('/full-analysis-report')
def get_full_analysis_report():
    """
    Runs the full spend analysis and returns the complete, detailed report from Agent D.
    This is the main data source for any client or frontend.
    """
    try:
        report = agent_d.generate_spend_analysis_report()
        return report
    except Exception as e:
        # --- TEMPORARY DEBUGGING CODE ---
        print("\n" + "="*20 + " AN ERROR OCCURRED " + "="*20)
        traceback.print_exc() # This prints the full, detailed error to your terminal
        print("="*61 + "\n")
        # --- END DEBUGGING CODE ---
        raise HTTPException(status_code=500, detail=f"Spend analysis failed: {str(e)}")