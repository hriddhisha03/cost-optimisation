# app/config.py
import os

# Database Configuration
POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://postgres:password@localhost:5432/procurement_db")
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
NEO4J_URL = os.getenv("NEO4J_URL", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# Demo mode - use in-memory data if databases not available
USE_DEMO_MODE = os.getenv("USE_DEMO_MODE", "true").lower() == "true"
