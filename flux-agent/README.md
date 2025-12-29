# Flux Agent

Production-grade local agent for Flux DevOps cost optimizer.

## Features

- Collects system, Docker, and process metrics locally
- No cloud credentials required
- Read-only operations
- Automatic retry with backoff
- Structured logging
- Configurable collection intervals

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Run once

```bash
python scripts/run_agent.py --once
```

### Run continuously

```bash
python scripts/run_agent.py
```

### Configuration

Set environment variables:

```bash
export FLUX_BACKEND_URL="http://localhost:8001"
export FLUX_COLLECTION_INTERVAL="300"  # seconds
```

## Requirements

- Python 3.11+
- psutil
- docker (optional, for container monitoring)
- requests
- schedule
- pydantic
