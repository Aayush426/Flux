# Flux - DevOps Cost & Efficiency Optimization Platform

**Production-grade platform for detecting cost waste and efficiency issues in your infrastructure**

## 🎯 Overview

Flux is a complete DevOps cost optimization solution consisting of:

- **Backend (FastAPI)**: Stateless analysis engine with rule-based + ML inference
- **Agent (Python)**: Local data collector (system, Docker, processes)
- **Frontend (React)**: Modern analytics dashboard

### Core Principles

✅ No paid APIs  
✅ No expiring free tiers  
✅ No cloud credentials required  
✅ No uploads required  
✅ Read-only operations  
✅ Trust-first design  
✅ Works forever, locally, for free  

---

## 🏗️ Architecture

```
┌──────────────┐
│ Flux Agent   │ (Collects local system/Docker/process data)
│ (Local)      │
└──────┬───────┘
       │ POST /api/cost/analyze
       ▼
┌──────────────┐
│ Flux Backend │ (Analyzes resources, runs rules + ML)
│ (FastAPI)    │
└──────┬───────┘
       │ JSON Response
       ▼
┌──────────────┐
│ Frontend     │ (Displays insights, recommendations)
│ (React)      │
└──────────────┘
```

### Data Flow

1. **Agent** collects real-time local metrics (psutil, Docker API)
2. **Agent** normalizes data to standard resource model
3. **Agent** sends payload to backend
4. **Backend** executes rules (deterministic)
5. **Backend** applies ML confidence scoring (optional)
6. **Backend** returns findings + recommendations
7. **Frontend** visualizes insights

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (optional, for container monitoring)

### 1. Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Train ML model (optional)
python scripts/train_model.py

# Start backend
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Backend runs at: `http://localhost:8001`  
API docs: `http://localhost:8001/docs`

### 2. Agent Setup

```bash
cd flux-agent

# Install dependencies
pip install -r requirements.txt

# Run once
python scripts/run_agent.py --once

# Run continuously (5min intervals)
python scripts/run_agent.py
```

**Configuration**:

```bash
export FLUX_BACKEND_URL="http://localhost:8001"
export FLUX_COLLECTION_INTERVAL="300"  # seconds
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
yarn install

# Start dev server
yarn start
```

Frontend runs at: `http://localhost:3000`

---

## 📁 Project Structure

### Backend (`/backend`)

```
backend/
├── app/
│   ├── main.py              # FastAPI application
│   ├── api/
│   │   └── cost.py          # /api/cost/analyze endpoint
│   ├── engine/
│   │   ├── rules/           # Rule engine (5 rules)
│   │   ├── ml_inference.py  # ML confidence scoring
│   │   └── executor.py      # Analysis orchestrator
│   ├── domain/
│   │   └── models.py        # Pydantic models
│   ├── core/
│   │   └── config.py        # Configuration
│   └── models/
│       └── cost_model.joblib # Trained ML model
├── scripts/
│   └── train_model.py       # ML model training
└── requirements.txt
```

### Agent (`/flux-agent`)

```
flux-agent/
├── agent/
│   ├── main.py              # Main orchestrator
│   ├── config.py            # Configuration
│   ├── collectors/          # Data collectors
│   │   ├── system.py        # psutil metrics
│   │   ├── docker.py        # Docker Engine API
│   │   └── processes.py     # Long-running processes
│   ├── normalizer/          # Data normalization
│   ├── sender/
│   │   └── http.py          # HTTP sender with retries
│   ├── runtime/
│   │   └── scheduler.py     # Periodic execution
│   └── models/
│       └── resource.py      # Resource model
└── requirements.txt
```

### Frontend (`/frontend`)

```
frontend/src/
├── App.js
├── components/
│   ├── Dashboard.js         # Main dashboard
│   ├── FindingsTable.js     # Findings display
│   └── ui/                  # Shadcn components
└── App.css
```

---

## 🧠 Rule Engine

### Rules Implemented

1. **IdleComputeRule**: Detects compute resources with low CPU utilization
2. **UnattachedStorageRule**: Finds unattached storage volumes
3. **LongRunningContainersRule**: Identifies containers running too long
4. **OverprovisionedDiskRule**: Detects oversized disk allocations
5. **ZombieProcessesRule**: Finds stale long-running processes

### Rule Characteristics

- Deterministic (always same output for same input)
- Explainable (clear reasoning)
- Modular (easy to add/remove)
- Independent of ML

---

## 🤖 ML Layer

### Purpose

ML **does not decide truth** — it only influences **confidence scores**.

### Features

- Random Forest model trained on synthetic data
- Features: age, cost, CPU util, size, state, savings
- Adjusts confidence based on resource patterns
- Graceful fallback if model unavailable
- Optional (system works without it)

### Training

```bash
cd backend
python scripts/train_model.py
```

Model saved to: `backend/app/models/cost_model.joblib`

---

## 📊 API Reference

### POST `/api/cost/analyze`

**Request**:

```json
{
  "resources": [
    {
      "id": "string",
      "kind": "compute | storage | container | process",
      "state": "running | stopped | unused | unattached",
      "age_days": 45.0,
      "monthly_cost": 150.0,
      "cpu_util": 3.5,
      "size_gb": 500.0,
      "name": "optional-name"
    }
  ]
}
```

**Response**:

```json
{
  "summary": {
    "total_resources": 5,
    "total_monthly_cost": 435.0,
    "potential_monthly_savings": 292.5,
    "waste_percentage": 67.2,
    "high_confidence_savings": 185.0
  },
  "findings": [
    {
      "resource_id": "compute-001",
      "resource_kind": "compute",
      "issue_type": "idle_compute",
      "severity": "high",
      "description": "Compute resource running with 3.5% CPU utilization for 45 days",
      "potential_savings_monthly": 135.0,
      "confidence": 0.95,
      "recommendation": "Consider stopping or downsizing this resource...",
      "rule_triggered": "IdleComputeRule"
    }
  ],
  "analyzed_at": "2025-12-29T22:45:00Z",
  "total_findings": 5
}
```

---

## 🔧 Configuration

### Backend (`backend/app/core/config.py`)

```python
IDLE_CPU_THRESHOLD = 10.0            # percent
IDLE_AGE_THRESHOLD = 7               # days
LONG_RUNNING_THRESHOLD = 30          # days
OVERPROVISIONED_DISK_THRESHOLD = 100 # GB
ZOMBIE_PROCESS_AGE_THRESHOLD = 14    # days

# Cost estimates (monthly USD)
COMPUTE_COST_PER_UNIT = 50.0
STORAGE_COST_PER_GB = 0.10
CONTAINER_COST_PER_UNIT = 30.0
PROCESS_COST_PER_UNIT = 10.0
```

### Agent (`flux-agent/agent/config.py`)

```python
BACKEND_URL = "http://localhost:8001"
COLLECTION_INTERVAL_SECONDS = 300
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 2
```

---

## 🧪 Testing

### Backend Health Check

```bash
curl http://localhost:8001/api/cost/health
```

### Manual Analysis Test

```bash
curl -X POST http://localhost:8001/api/cost/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "resources": [{
      "id": "test-001",
      "kind": "compute",
      "state": "running",
      "age_days": 45,
      "monthly_cost": 150.0,
      "cpu_util": 3.5
    }]
  }'
```

### Agent Test (Single Run)

```bash
cd flux-agent
python scripts/run_agent.py --once
```

---

## 🎨 Frontend Features

- **Modern dark analytics dashboard**
- **Real-time cost metrics**
- **Findings with severity badges**
- **Confidence scores with progress bars**
- **Actionable recommendations**
- **Responsive design**
- **Toast notifications**

---

## 🔒 Security & Privacy

- **No credentials stored**: Agent never stores API keys or secrets
- **Read-only access**: Agent only reads system metrics
- **Local execution**: All data collection happens locally
- **Stateless backend**: No user data persistence
- **No external dependencies**: Works entirely offline

---

## 📈 Extending Flux

### Adding a New Rule

1. Create file: `backend/app/engine/rules/my_rule.py`

```python
from typing import List
from app.domain.models import Resource, Finding

class MyRule:
    def evaluate(self, resources: List[Resource]) -> List[Finding]:
        findings = []
        # Your logic here
        return findings
```

2. Register in `backend/app/engine/rules/__init__.py`:

```python
from app.engine.rules.my_rule import MyRule

class RuleEngine:
    def __init__(self):
        self.rules = [
            # ... existing rules
            MyRule(),
        ]
```

### Adding a New Collector

1. Create file: `flux-agent/agent/collectors/my_collector.py`
2. Implement `collect()` method
3. Create normalizer in `flux-agent/agent/normalizer/my_normalizer.py`
4. Register in `flux-agent/agent/main.py`

---

## 📝 Production Deployment

### Backend (Docker)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app/ ./app/
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

### Frontend (Docker)

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package.json yarn.lock ./
RUN yarn install
COPY . .
RUN yarn build
FROM nginx:alpine
COPY --from=0 /app/build /usr/share/nginx/html
```

### Agent (Systemd Service)

```ini
[Unit]
Description=Flux Agent
After=network.target

[Service]
Type=simple
User=flux
WorkingDirectory=/opt/flux-agent
ExecStart=/usr/bin/python3 /opt/flux-agent/scripts/run_agent.py
Restart=always

[Install]
WantedBy=multi-user.target
```

---

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- Additional rules (network waste, redundant resources)
- More collectors (Kubernetes, cloud APIs with optional credentials)
- Enhanced ML models
- Better visualizations
- Alert integrations

---

## 📄 License

MIT License - feel free to use in your projects.

---

## 🎯 Key Takeaways

✨ **Trust-first**: No credentials, no uploads, no cloud dependencies  
✨ **Production-ready**: Clean architecture, proper error handling, structured logging  
✨ **Extensible**: Easy to add rules, collectors, and features  
✨ **Free forever**: No paid APIs, no expiring tiers  
✨ **ML-optional**: Works great with or without machine learning  
✨ **Real-time**: Actual local data, not estimates or cloud billing delays  

---

## 📞 Support

For issues or questions:
- Check API docs: `http://localhost:8001/docs`
- Review logs: Backend stdout, Agent stdout
- Test with `--once` flag for agent debugging

---

**Built with care for DevOps engineers who want to optimize costs without compromising privacy or security.**
