# run_report.py (Focused Version)

import requests
import sys

# You'll need to install the 'requests' library:
# pip install requests

def display_focused_report(analysis_report: dict):
    """
    Takes the JSON report from the API and prints a focused,
    agent-centric summary of the optimization plan.
    """
    summary = analysis_report.get("summary", {})
    consolidation = analysis_report.get("consolidation_opportunities", {})
    opportunities = consolidation.get("opportunities", [])
    
    total_potential_savings = summary.get("consolidation_savings", 0)
    savings_in_crores = total_potential_savings / 10_000_000

    print("="*60)
    print("🚀 Procurement Optimization Plan 🚀")
    print("="*60)

    # 1. The most important number: Total potential savings.
    print(f"\n## 💰 Total Estimated Savings: ₹ {total_potential_savings:,.2f} (≈ {savings_in_crores:.2f} Cr)")
    print("-" * 60)

    # 2. Which agents (suppliers) are involved and how much they save.
    print("\n## 👤 Agent Actions & Savings Breakdown")
    if not opportunities:
        print("  - No specific supplier consolidation opportunities found.")
    else:
        print("  (Savings are achieved by consolidating spend to top-performing suppliers)")
        for opp in opportunities:
            best_supplier = opp['best_supplier']
            savings = opp['potential_savings']
            
            print(f"\n  - Consolidate to Agent: '{best_supplier['name']}' ({opp['category']})")
            print(f"    Potential Savings: ₹ {savings:,.2f}")
    print("-" * 60)
    
    # 3. The exact flow of how to achieve the savings.
    print("\n## ↔️ Recommended Spend Flows")
    if not opportunities:
        print("  - No consolidation flows to recommend.")
    else:
        print(f"{'Move Spend From':<25} -> {'Consolidate To':<25}")
        print(f"{'-'*25} -> {'-'*25}")
        for opp in opportunities:
            best_supplier_name = opp['best_supplier']['name']
            
            for other_supplier in opp['other_suppliers']:
                from_agent = other_supplier['name']
                to_agent = best_supplier_name
                print(f"{from_agent:<25} -> {to_agent:<25}")
    print("="*60)

def main():
    """
    Main function to call the API and generate the report.
    """
    API_URL = "http://127.0.0.1:8000/full-analysis-report"    
    print("Hold on... Contacting Agent D to get the optimization plan...")

    try:
        response = requests.get(API_URL)
        response.raise_for_status()
        analysis_data = response.json()
        print("Success! Formatting the plan...\n")
        
        display_focused_report(analysis_data)

    except requests.exceptions.RequestException as e:
        print(f"\n🚨 Error: Could not connect to the API server.", file=sys.stderr)
        print(f"   - Please make sure the FastAPI server is running.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n🚨 An unexpected error occurred: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()