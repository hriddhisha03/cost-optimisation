// frontend/src/App.jsx

import { useState } from 'react';
import axios from 'axios';
import './App.css';
function App() {
  const [results, setResults] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleRunAnalysis = async () => {
    setIsLoading(true);
    setError(null);
    setResults(null);

    try {
      const response = await axios.get("http://127.0.0.1:8000/full-analysis-report");
      console.log("Data received from API:", response.data);
      setResults(response.data);
    } catch (err) {
      setError("Failed to connect to the API. Is the backend server running?");
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🚀 Multi-Agent Procurement Optimization System</h1>
        <p>Click the button to run the full analysis.</p>
        
        <button onClick={handleRunAnalysis} disabled={isLoading}>
          {isLoading ? '🤖 Agents are thinking...' : '▶️ Run Full Analysis'}
        </button>

        <div className="results-container">
          {error && <p className="error">{error}</p>}
          
          {/* This is the key part. We now have a check to ensure 'results'
            is not null before we try to render the detailed display.
          */}
          {results && <ResultsDisplay rawAPIData={results} />}
        </div>
      </header>
    </div>
  );
}

// We are moving the display logic into its own component for cleanliness
function ResultsDisplay({ rawAPIData }) {
  // Destructure the data from the API response to match the JSON you provided
  const summary = rawAPIData.summary;
  const consolidationData = rawAPIData.consolidation_opportunities;
  const maverickData = rawAPIData.maverick_analysis;

  // The supervisor logic is now simulated here on the frontend
  const recommendations = [];
  if (summary.consolidation_savings > 0) {
    recommendations.push(`✅ [High Priority] Proceed with supplier consolidation plan to save ₹${summary.consolidation_savings.toLocaleString('en-IN')}.`);
  } else {
    recommendations.push("ℹ️ No major consolidation savings found at this time.");
  }
  if (maverickData.maverick_count > 0) {
      recommendations.push(`⚠️ [Action Required] Review ${maverickData.maverick_count} maverick suppliers with a total spend of ₹${summary.maverick_spend.toLocaleString('en-IN')}.`)
  }

  return (
    <div className="results-wrapper">
        <div className="recommendations-card">
            <h3>✅ Supervisor's Final Recommendations</h3>
            <ul>
                {recommendations.map((rec, index) => (
                    <li key={index}>{rec}</li>
                ))}
            </ul>
        </div>

        <div className="agents-grid">
            {/* --- AGENT D: CONSOLIDATION --- */}
            <AgentReport title="Agent D: Consolidation Savings" icon="💰">
                <p><strong>Total Potential Savings:</strong> ₹{summary.consolidation_savings.toLocaleString('en-IN', { maximumFractionDigits: 2 })}</p>
                {consolidationData.opportunities.length > 0 && 
                    <ul>
                        {consolidationData.opportunities.slice(0, 3).map((opp, i) => ( // Show first 3 opportunities
                            <li key={i}>Consolidate suppliers in <strong>{opp.category}</strong> to save ₹{opp.potential_savings.toLocaleString('en-IN', { maximumFractionDigits: 2 })}.</li>
                        ))}
                    </ul>
                }
            </AgentReport>

            {/* --- AGENT D: MAVERICK SPEND --- */}
            <AgentReport title="Agent D: Maverick Spend" icon="🚩">
                <p><strong>Suppliers Flagged:</strong> {maverickData.maverick_count}</p>
                <p><strong>Total Maverick Spend:</strong> ₹{summary.maverick_spend.toLocaleString('en-IN', { maximumFractionDigits: 2 })}</p>
                {maverickData.maverick_suppliers.length > 0 &&
                    <ul>
                        {maverickData.maverick_suppliers.slice(0, 3).map((sup, i) => ( // Show first 3 flagged
                            <li key={i}>Flagged: <strong>{sup.supplier_name}</strong> for '{sup.reasons[0]}'.</li>
                        ))}
                    </ul>
                }
            </AgentReport>

             {/* --- We can add placeholder cards for other agents --- */}
            <AgentReport title="Agent A: Supplier Management" icon="👤">
                <p>Data from Agent A would be displayed here (e.g., contract expiries).</p>
            </AgentReport>
            <AgentReport title="Agent C: Payment Analysis" icon="💳">
                <p>Data from Agent C would be displayed here (e.g., invoice flags).</p>
            </AgentReport>
        </div>
    </div>
  );
}

// This is the reusable card component
function AgentReport({ title, icon, children }) {
  return (
    <div className="agent-card">
      <h3>{icon} {title}</h3>
      <div className="agent-card-content">
        {children}
      </div>
    </div>
  );
}

export default App;