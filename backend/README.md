# Flux Backend

Stateless FastAPI backend for cost analysis.

## Features

- Rule-based analysis engine
- ML-powered confidence scoring
- OpenAPI documentation
- Production-ready error handling
- Structured logging

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

## Training ML Model

```bash
python scripts/train_model.py
```

## API Documentation

Visit: http://localhost:8001/docs

## Architecture

```
app/
├── main.py              # FastAPI app
├── api/                 # API endpoints
├── engine/              # Analysis engine
│   ├── rules/          # Rule implementations
│   ├── ml_inference.py # ML confidence scoring
│   └── executor.py     # Orchestrator
├── domain/              # Data models
└── core/                # Configuration
```

## Adding Rules

Create a new rule in `app/engine/rules/`:

```python
class MyRule:
    def evaluate(self, resources: List[Resource]) -> List[Finding]:
        findings = []
        # Your logic
        return findings
```

Register in `app/engine/rules/__init__.py`.
