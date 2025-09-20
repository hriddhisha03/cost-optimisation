# app/agents/agent_d.py

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from typing import List, Dict
from app.database import get_neo4j_session, get_postgres_session
import random
from datetime import datetime

class SpendAnalysisAgent:
    """
    Agent D: Spend Analysis Agent
    Analyzes spending patterns, detects maverick spend & opportunities
    """
    def __init__(self):
        self.scaler = StandardScaler()
        self.kmeans_model = None
        self.dbscan_model = None

    def load_spending_data(self) -> pd.DataFrame:
        """For demo, create sample data."""
        sample_data = self._create_sample_spending_data()
        return pd.DataFrame(sample_data)

    def _create_sample_spending_data(self) -> List[Dict]:
        """Create realistic sample spending data for demo."""
        categories = ["Electronics", "Raw Materials", "Services", "Logistics", "IT"]
        suppliers = []
        for i in range(100):
            category = random.choice(categories)
            base_spend = {
                "Electronics": random.uniform(50000, 500000),
                "Raw Materials": random.uniform(100000, 1000000),
                "Services": random.uniform(20000, 200000),
                "Logistics": random.uniform(30000, 300000),
                "IT": random.uniform(40000, 400000)
            }[category]
            suppliers.append({
                "supplier_id": f"SUP{i:03d}", "category": category,
                "supplier_name": f"Supplier {i+1}",
                "total_spend": round(base_spend * random.uniform(0.5, 2.0), 2),
                "order_count": random.randint(5, 50),
                "avg_order_value": round(base_spend / random.randint(5, 50), 2),
                "performance_score": round(random.uniform(2.0, 5.0), 2),
                "delivery_time_avg": round(random.uniform(1, 30), 1),
                "defect_rate": round(random.uniform(0.1, 5.0), 2)
            })
        return suppliers

    def prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """Prepare features for clustering"""
        features = ['total_spend', 'order_count', 'avg_order_value', 'performance_score', 'delivery_time_avg', 'defect_rate']
        df_clean = df[features].fillna(df[features].mean())
        return self.scaler.fit_transform(df_clean)

    def perform_kmeans_clustering(self, features: np.ndarray, n_clusters: int = 5) -> Dict:
        """Perform K-means clustering"""
        self.kmeans_model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = self.kmeans_model.fit_predict(features)
        return {"labels": cluster_labels.tolist()}

    def detect_maverick_spending(self, df: pd.DataFrame, cluster_labels: List[int]) -> Dict:
        """Detect potential maverick spending based on clusters"""
        # FIX: Convert list to Pandas Series for correct boolean indexing
        cluster_labels_series = pd.Series(cluster_labels, index=df.index)
        maverick_indicators = []
        
        for idx, row in df.iterrows():
            cluster_id = cluster_labels_series[idx]
            is_maverick = False
            reasons = []

            if row['total_spend'] > df['total_spend'].quantile(0.8) and row['performance_score'] < 3.0:
                is_maverick = True
                reasons.append("High spend with low performance")
            if row['defect_rate'] > df['defect_rate'].quantile(0.9):
                is_maverick = True
                reasons.append("High defect rate")

            cluster_spends = df[cluster_labels_series == cluster_id]['total_spend']
            # FIX: Add safety check to prevent division by zero
            if len(cluster_spends) > 1 and cluster_spends.std() > 0:
                z_score = abs((row['total_spend'] - cluster_spends.mean()) / cluster_spends.std())
                if z_score > 2:
                    is_maverick = True
                    reasons.append("Unusual spending pattern")
            
            if is_maverick:
                maverick_indicators.append({
                    "supplier_id": row['supplier_id'],
                    "supplier_name": row['supplier_name'],
                    "category": row['category'],
                    # FIX: Cast all numbers to standard Python types for JSON compatibility
                    "total_spend": float(row['total_spend']),
                    "performance_score": float(row['performance_score']),
                    "reasons": reasons,
                    "cluster_id": int(cluster_id)
                })
        
        return {
            "maverick_suppliers": maverick_indicators,
            "total_maverick_spend": float(sum(m['total_spend'] for m in maverick_indicators)),
            "maverick_count": int(len(maverick_indicators))
        }

    def identify_consolidation_opportunities(self, df: pd.DataFrame, cluster_labels: List[int]) -> Dict:
        """Identify supplier consolidation opportunities"""
        consolidation_opportunities = []
        df['cluster'] = cluster_labels
        cluster_categories = df.groupby(['cluster', 'category'])
        
        for (cluster_id, category), group in cluster_categories:
            if len(group) > 1:
                best_supplier = group.loc[group['performance_score'].idxmax()]
                other_suppliers = group[group['supplier_id'] != best_supplier['supplier_id']]
                potential_savings = other_suppliers['total_spend'].sum() * 0.10

                if potential_savings > 0:
                    consolidation_opportunities.append({
                        # FIX: Cast all numbers to standard Python types
                        "cluster_id": int(cluster_id),
                        "category": category,
                        "total_spend": float(group['total_spend'].sum()),
                        "supplier_count": int(len(group)),
                        "best_supplier": {
                            "id": best_supplier['supplier_id'],
                            "name": best_supplier['supplier_name'],
                            "performance_score": float(best_supplier['performance_score'])
                        },
                        "other_suppliers": [{
                            "id": row['supplier_id'], "name": row['supplier_name'],
                            "spend": float(row['total_spend']), "performance": float(row['performance_score'])
                        } for _, row in other_suppliers.iterrows()],
                        "potential_savings": float(potential_savings)
                    })
        
        # GUARANTEED FIX: The total is calculated directly from the final list.
        total_savings_from_opportunities = sum(opp['potential_savings'] for opp in consolidation_opportunities)
        
        return {
            "opportunities": consolidation_opportunities,
            "total_potential_savings": total_savings_from_opportunities
        }

    def generate_spend_analysis_report(self) -> Dict:
        """Generate comprehensive spend analysis report"""
        df = self.load_spending_data()
        features = self.prepare_features(df)
        kmeans_result = self.perform_kmeans_clustering(features, n_clusters=5)
        maverick_analysis = self.detect_maverick_spending(df, kmeans_result['labels'])
        consolidation_analysis = self.identify_consolidation_opportunities(df, kmeans_result['labels'])
        
        # FIX: Ensure total_spend is not zero to prevent division by zero for percentage
        total_spend = df['total_spend'].sum()
        if total_spend > 0:
            maverick_percentage = (maverick_analysis['total_maverick_spend'] / total_spend) * 100
        else:
            maverick_percentage = 0
            
        return {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                # FIX: Cast all numbers to standard Python types
                "total_suppliers": int(len(df)),
                "total_spend": float(total_spend),
                "maverick_spend": float(maverick_analysis['total_maverick_spend']),
                "maverick_percentage": float(maverick_percentage),
                "consolidation_savings": float(consolidation_analysis['total_potential_savings'])
            },
            "maverick_analysis": maverick_analysis,
            "consolidation_opportunities": consolidation_analysis,
        }