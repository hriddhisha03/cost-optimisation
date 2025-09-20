# orchestrator.py (Supervisor Agent S)

from app.agents.agent_a import SupplierManagementAgent
from app.agents.agent_b import ContractsOperationsAgent
from app.agents.agent_c import ProcurementPaymentsAgent
from app.agents.agent_d import SpendAnalysisAgent

class SupervisorAgent:
    def __init__(self):
        self.agent_a = SupplierManagementAgent()
        self.agent_b = ContractsOperationsAgent()
        self.agent_c = ProcurementPaymentsAgent()
        self.agent_d = SpendAnalysisAgent()

    def run_full_optimization(self):
        print("Supervisor Agent S: Starting full procurement optimization...\n" + "="*50)

        # Step 1: All agents run their specialized analysis
        supplier_alerts = self.agent_a.run_analysis()
        negotiation_report = self.agent_b.run_analysis()
        payment_flags = self.agent_c.run_analysis()
        spend_report = self.agent_d.generate_spend_analysis_report()
        
        print("\n" + "="*50 + "\nSupervisor Agent S: Consolidating intelligence...\n" + "="*50)
        
        # Step 2: Supervisor summarizes the findings from each agent
        print(f"\n[Agent A Report]: Found {len(supplier_alerts)} supplier issue(s).")
        for alert in supplier_alerts:
            print(f"  - Alert: {alert['reason']} for {alert['supplier_id']} - {alert['details']}")

        print(f"\n[Agent C Report]: Flagged {len(payment_flags)} invoice(s).")
        for flag in payment_flags:
            print(f"  - Flag: {flag['reason']} for Invoice/PO: {flag.get('invoice_id') or flag.get('po_id')}")

        print(f"\n[Agent B Report]: Raw material price forecast complete.")
        print(f"  - Outcome: {negotiation_report['outcome']}")
        print(f"  - Savings vs Market: ₹{negotiation_report['savings_vs_market']:,.2f} per unit.")

        savings = spend_report['summary']['consolidation_savings']
        print(f"\n[Agent D Report]: Found potential spend consolidation savings.")
        print(f"  - Total Savings: ₹{savings:,.2f}.")

        # Step 3: Supervisor Agent S generates the final, hybrid recommendation
        self.make_final_recommendation(supplier_alerts, payment_flags, spend_report, negotiation_report)
        
    def make_final_recommendation(self, alerts_a, flags_c, report_d, report_b):
        print("\n" + "="*50 + "\n[Supervisor S] Final Recommendations:\n" + "="*50)
        recommendations = []
        
        # Logic based on Agent D's findings
        savings = report_d['summary']['consolidation_savings']
        if savings > 0:
            if not alerts_a and not flags_c:
                recommendations.append("✅ [High Priority] Proceed with supplier consolidation plan to save ₹{_savings:,.2f}.".format(_savings=savings))
            else:
                recommendations.append("⚠️ [Action Required] Hold consolidation plan. Address supplier performance/payment flags first.")
        else:
            recommendations.append("ℹ️ No major consolidation savings found at this time.")

        # Logic based on Agent B's findings
        if report_b['forecasted_price_in_30_days'] < report_b['negotiated_price']:
             recommendations.append("📈 [Opportunity] Raw material prices are forecast to decrease. Consider delaying bulk purchases.")
        
        # Logic based on Agent A's findings
        for alert in alerts_a:
            if "Expiring" in alert['reason']:
                recommendations.append(f"🔒 [Action Required] Renew contract for {alert['supplier_id']}.")
        
        if not recommendations:
            recommendations.append("✅ All systems normal. No critical actions required.")
            
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec}")


if __name__ == "__main__":
    supervisor = SupervisorAgent()
    supervisor.run_full_optimization()