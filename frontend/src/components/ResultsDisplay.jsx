import React from 'react';
import AgentReport from './AgentReport';
import './ResultsDisplay.css';

function ResultsDisplay({ results }) {
  // Destructure for easier access
  const { 
    supervisor_recommendations, 
    agent_a_alerts, 
    agent_b_report,
    agent_c_flags, 
    agent_d_report 
  } = results;

  const savings = agent_d_report.summary.consolidation_savings;

  return (
    <div className="results-wrapper">
      <div className="recommendations-card">
        <h3>✅ Supervisor's Final Recommendations</h3>
        <ul>
          {supervisor_recommendations.map((rec, index) => (
            <li key={index}>{rec}</li>
          ))}
        </ul>
      </div>

      <div className="agents-grid">
        <AgentReport title="Agent A: Supplier Management" icon="👤">
            {agent_a_alerts.length > 0 ? (
                <ul>
                    {agent_a_alerts.map((alert, i) => <li key={i}>{alert.details}</li>)}
                </ul>
            ) : <p>No supplier issues found.</p>}
        </AgentReport>
        
        <AgentReport title="Agent B: Contracts & Operations" icon="📈">
            <p><strong>Outcome:</strong> {agent_b_report.outcome}</p>
            <p>
                <strong>Savings vs Market:</strong> 
                ₹{agent_b_report.savings_vs_market.toLocaleString('en-IN', { maximumFractionDigits: 2 })} per unit
            </p>
        </AgentReport>

        <AgentReport title="Agent C: Procurement & Payments" icon="💳">
            {agent_c_flags.length > 0 ? (
                <ul>
                    {agent_c_flags.map((flag, i) => <li key={i}>{flag.reason} for {flag.invoice_id || flag.po_id || 'N/A'}</li>)}
                </ul>
            ) : <p>No payment issues found.</p>}
        </AgentReport>

        <AgentReport title="Agent D: Spend Analysis" icon="💰">
            <p>
                <strong>Total Potential Savings:</strong> 
                ₹{savings.toLocaleString('en-IN', { maximumFractionDigits: 2 })}
            </p>
        </AgentReport>
      </div>
    </div>
  );
}

export default ResultsDisplay;