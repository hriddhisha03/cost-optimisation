# Procurement Optimisation System

A multi-agent AI system for automotive procurement optimization with specialized agents for supplier management, contracting, procurement, spend analysis, and orchestration.

## 🏗️ Architecture

### Backend (FastAPI)
- **Agent A**: Supplier Management (ML anomaly detection, NLP for contracts)
- **Agent B**: Contracts & Operations (AI-driven e-auctions, RL negotiation bots)
- **Agent C**: Procurement & Payments (OCR + NLP for invoice validation, fraud detection)
- **Agent D**: Spend Analysis (Clustering, Graph analytics, Prescriptive analytics)
- **Agent S**: Supervisor Agent (Multi-agent orchestration, Workflow automation)

### Frontend (React)
- Interactive dashboard showing agent performance and savings
- Real-time data visualization
- Agent interaction monitoring

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- (Optional) PostgreSQL, MongoDB, Neo4j for production

### Backend Setup

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create and activate virtual environment:**
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows
# or
source .venv/bin/activate   # Linux/Mac
```

3. **Install dependencies:**
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

4. **Start the backend server:**
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start the development server:**
```bash
npm run dev
```

4. **Open your browser:**
Visit `http://localhost:5173`

## 📊 Agent D - Spend Analysis

The system includes a fully functional Agent D that performs:

### Clustering Analysis
- **K-means clustering** to group suppliers by spending patterns
- **DBSCAN clustering** to detect outliers and anomalies
- **Feature scaling** for optimal clustering performance

### Maverick Spend Detection
- Identifies suppliers with high spend but low performance
- Flags unusual spending patterns using statistical analysis
- Provides detailed reasons for maverick classification

### Supplier Consolidation Opportunities
- Analyzes clusters to find consolidation opportunities
- Calculates potential savings from supplier consolidation
- Recommends best-performing suppliers within clusters

### Graph Analytics
- Maps supplier relationships using Neo4j
- Analyzes supplier networks and dependencies
- Identifies competitive and partnership relationships

## 🔧 API Endpoints

### Core Agent Endpoints
- `GET /agents` - List all agents
- `GET /summary` - Get savings summary
- `GET /orchestration/status` - System status

### Agent D - Spend Analysis
- `POST /init-databases` - Initialize databases with sample data
- `GET /agent-d/spend-analysis` - Comprehensive spend analysis report
- `GET /agent-d/maverick-spend` - Maverick spending analysis
- `GET /agent-d/consolidation-opportunities` - Consolidation opportunities
- `GET /agent-d/supplier-relationships` - Supplier relationship analysis
- `GET /agent-d/clustering-analysis` - Clustering analysis results

### Multi-Agent Communication
- `POST /alert/supplier-performance` - Agent A sends alerts to Supervisor
- `GET /alerts` - View all alerts
- `POST /command/execute` - Execute commands between agents
- `GET /commands` - View all commands

## 🧪 Testing the System

1. **Initialize sample data:**
```bash
curl -X POST http://127.0.0.1:8000/init-databases
```

2. **Get spend analysis:**
```bash
curl http://127.0.0.1:8000/agent-d/spend-analysis
```

3. **View API documentation:**
Visit `http://127.0.0.1:8000/docs`

## 📈 Expected Results

Based on the analysis, you should see:
- **Expected Savings**: ₹77.25 Cr (weighted by probability)
- **Conservative Savings**: ₹60.5 Cr (minimum with probability)
- **Optimistic Savings**: ₹140 Cr (maximum potential)

### Agent-Specific Savings:
- **Agent A (Supplier Management)**: 2-3% (₹20-30 Cr) - 70% probability
- **Agent B (Contracts & Operations)**: 3-5% (₹30-50 Cr) - 60% probability  
- **Agent C (Procurement & Payments)**: 1-2% (₹10-20 Cr) - 80% probability
- **Agent D (Spend Analysis)**: 2-3% (₹20-30 Cr) - 65% probability
- **Agent S (Supervisor)**: 1% (₹10 Cr) - 75% probability

## 🔮 Next Steps

1. **Agent A Implementation**: Add ML anomaly detection for supplier KPIs
2. **Agent B Implementation**: Build RL negotiation bots for contract optimization
3. **Agent C Implementation**: Integrate OCR and fraud detection for invoices
4. **Production Deployment**: Set up PostgreSQL, MongoDB, and Neo4j databases
5. **Apache Airflow Integration**: Add workflow orchestration for agent coordination

## 🛠️ Development

The system runs in demo mode by default, using in-memory data. For production:

1. Set up PostgreSQL, MongoDB, and Neo4j databases
2. Update connection strings in `app/config.py`
3. Set `USE_DEMO_MODE=false` in environment variables

## 📝 License

This project is for educational and demonstration purposes.
