import React from 'react';
import './AgentReport.css';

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

export default AgentReport;