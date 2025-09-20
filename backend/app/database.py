# app/database.py
# app/database.py

import os
import random  # <--- Add this line here
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
# ... the rest of your file continues belowfrom sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pymongo import MongoClient
from neo4j import GraphDatabase
from dotenv import load_dotenv
from app.config import POSTGRES_URL, MONGODB_URL, NEO4J_URL, NEO4J_USER, NEO4J_PASSWORD, USE_DEMO_MODE
load_dotenv()

# PostgreSQL setup
engine = create_engine(POSTGRES_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# MongoDB setup
mongo_client = MongoClient(MONGODB_URL)
mongodb = mongo_client.procurement_db

# Neo4j setup
neo4j_driver = GraphDatabase.driver(NEO4J_URL, auth=(NEO4J_USER, NEO4J_PASSWORD))

# PostgreSQL Models
class Supplier(Base):
    __tablename__ = "suppliers"
    
    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(String, unique=True, index=True)
    name = Column(String)
    category = Column(String)
    performance_score = Column(Float)
    delivery_time_avg = Column(Float)
    defect_rate = Column(Float)
    compliance_status = Column(String)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    
    id = Column(Integer, primary_key=True, index=True)
    po_id = Column(String, unique=True, index=True)
    supplier_id = Column(String, index=True)
    amount = Column(Float)
    category = Column(String)
    status = Column(String)
    created_at = Column(DateTime)
    approved_at = Column(DateTime)

class Invoice(Base):
    __tablename__ = "invoices"
    
    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(String, unique=True, index=True)
    po_id = Column(String, index=True)
    supplier_id = Column(String, index=True)
    amount = Column(Float)
    status = Column(String)
    is_duplicate = Column(Boolean, default=False)
    is_fraudulent = Column(Boolean, default=False)
    created_at = Column(DateTime)
    processed_at = Column(DateTime)

class SpendAnalysis(Base):
    __tablename__ = "spend_analysis"
    
    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(String, index=True)
    category = Column(String)
    total_spend = Column(Float)
    maverick_spend = Column(Float)
    cluster_id = Column(Integer)
    risk_score = Column(Float)
    created_at = Column(DateTime)

# Database connection functions
def get_postgres_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_mongodb():
    return mongodb

def get_neo4j_session():
    return neo4j_driver.session()

# Initialize databases
def init_databases():
    # Move the global declaration to the top of the function
    global USE_DEMO_MODE
    
    if USE_DEMO_MODE:
        print("Running in demo mode - using in-memory data")
        return
    
    try:
        # Create PostgreSQL tables
        Base.metadata.create_all(bind=engine)
        
        # Create MongoDB collections
        mongodb.suppliers.create_index("supplier_id")
        mongodb.contracts.create_index("contract_id")
        mongodb.rfps.create_index("rfp_id")
        
        # Create Neo4j constraints
        with neo4j_driver.session() as session:
            session.run("CREATE CONSTRAINT supplier_id IF NOT EXISTS FOR (s:Supplier) REQUIRE s.id IS UNIQUE")
            session.run("CREATE CONSTRAINT category_id IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE")

    except Exception as e:
        print(f"Database initialization failed, falling back to demo mode: {e}")
        # Now this modification is valid because of the global declaration at the top
        USE_DEMO_MODE = True

# Sample data generation
def create_sample_data():
    from datetime import datetime, timedelta
    import random
    
    # Create sample suppliers
    suppliers_data = []
    for i in range(50):
        suppliers_data.append({
            "supplier_id": f"SUP{i:03d}",
            "name": f"Supplier {i+1}",
            "category": random.choice(["Electronics", "Raw Materials", "Services", "Logistics", "IT"]),
            "performance_score": round(random.uniform(3.0, 5.0), 2),
            "delivery_time_avg": round(random.uniform(1, 30), 1),
            "defect_rate": round(random.uniform(0.1, 5.0), 2),
            "compliance_status": random.choice(["Compliant", "Warning", "Non-Compliant"]),
            "created_at": datetime.now() - timedelta(days=random.randint(1, 365)),
            "updated_at": datetime.now()
        })
    
    # Create sample purchase orders
    pos_data = []
    for i in range(200):
        supplier = random.choice(suppliers_data)
        pos_data.append({
            "po_id": f"PO{i:06d}",
            "supplier_id": supplier["supplier_id"],
            "amount": round(random.uniform(1000, 100000), 2),
            "category": supplier["category"],
            "status": random.choice(["Pending", "Approved", "Completed", "Cancelled"]),
            "created_at": datetime.now() - timedelta(days=random.randint(1, 90)),
            "approved_at": datetime.now() - timedelta(days=random.randint(1, 30)) if random.random() > 0.3 else None
        })
    
    # Create sample invoices
    invoices_data = []
    for i in range(300):
        po = random.choice(pos_data)
        invoices_data.append({
            "invoice_id": f"INV{i:06d}",
            "po_id": po["po_id"],
            "supplier_id": po["supplier_id"],
            "amount": round(po["amount"] * random.uniform(0.95, 1.05), 2),
            "status": random.choice(["Pending", "Approved", "Paid", "Rejected"]),
            "is_duplicate": random.random() < 0.05,  # 5% duplicates
            "is_fraudulent": random.random() < 0.02,  # 2% fraudulent
            "created_at": datetime.now() - timedelta(days=random.randint(1, 60)),
            "processed_at": datetime.now() - timedelta(days=random.randint(1, 30)) if random.random() > 0.2 else None
        })
    
    return suppliers_data, pos_data, invoices_data

# Neo4j sample data
def create_neo4j_sample_data():
    with neo4j_driver.session() as session:
        # Clear existing data
        session.run("MATCH (n) DETACH DELETE n")
        
        # Create supplier nodes
        for i in range(50):
            session.run("""
                CREATE (s:Supplier {
                    id: $supplier_id,
                    name: $name,
                    category: $category,
                    performance_score: $performance_score
                })
            """, 
            supplier_id=f"SUP{i:03d}",
            name=f"Supplier {i+1}",
            category=random.choice(["Electronics", "Raw Materials", "Services", "Logistics", "IT"]),
            performance_score=round(random.uniform(3.0, 5.0), 2)
            )
        
        # Create category nodes
        categories = ["Electronics", "Raw Materials", "Services", "Logistics", "IT"]
        for cat in categories:
            session.run("CREATE (c:Category {name: $name})", name=cat)
        
        # Create relationships
        for i in range(50):
            supplier_id = f"SUP{i:03d}"
            # Get supplier category
            result = session.run("MATCH (s:Supplier {id: $id}) RETURN s.category as category", id=supplier_id)
            category = result.single()["category"]
            
            # Create SUPPLIES relationship
            session.run("""
                MATCH (s:Supplier {id: $supplier_id})
                MATCH (c:Category {name: $category})
                CREATE (s)-[:SUPPLIES]->(c)
            """, supplier_id=supplier_id, category=category)
            
            # Create some supplier-to-supplier relationships (competitors/partners)
            if i < 45:
                competitor_id = f"SUP{(i+5):03d}"
                session.run("""
                    MATCH (s1:Supplier {id: $supplier1})
                    MATCH (s2:Supplier {id: $supplier2})
                    CREATE (s1)-[:COMPETES_WITH]->(s2)
                """, supplier1=supplier_id, supplier2=competitor_id)
