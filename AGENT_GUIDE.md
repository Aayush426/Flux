# Flux Agent - Complete Guide

## Overview

The Flux Agent is a **production-grade local data collector** that runs on your development machine or server. It collects real-time metrics without requiring cloud credentials or external API access.

## What It Collects

### 1. System Metrics (via psutil)
- CPU utilization
- Memory usage
- Disk usage and mount points

### 2. Docker Containers (via Docker Engine API)
- Running/stopped containers
- Container age and resource usage
- Image information

### 3. Long-Running Processes
- Process age
- CPU and memory consumption
- Potential zombie processes

## Installation

### Prerequisites

```bash
# Python 3.11+
python --version

# Docker (optional, for container monitoring)
docker --version
```

### Install Dependencies

```bash
cd flux-agent
pip install -r requirements.txt
```

Dependencies:
- `psutil` - System metrics
- `docker` - Docker API client
- `requests` - HTTP communication
- `pydantic` - Data validation
- `schedule` - Periodic execution

## Configuration

### Environment Variables

```bash
# Backend URL (required)
export FLUX_BACKEND_URL="http://localhost:8001"

# Collection interval in seconds (default: 300 = 5 minutes)
export FLUX_COLLECTION_INTERVAL="300"
```

### Config File

Edit `agent/config.py` to customize:

```python
# Cost estimates (monthly USD)
COMPUTE_COST_PER_UNIT = 50.0
STORAGE_COST_PER_GB = 0.10
CONTAINER_COST_PER_UNIT = 30.0
PROCESS_COST_PER_UNIT = 10.0

# Thresholds
DISK_SIZE_THRESHOLD_GB = 10.0
PROCESS_MIN_AGE_DAYS = 1.0
```

## Usage

### Single Run (Testing)

```bash
python scripts/run_agent.py --once
```

This runs collection once and exits. Perfect for testing.

### Continuous Mode (Production)

```bash
python scripts/run_agent.py
```

Runs continuously with scheduled collection every 5 minutes (configurable).

### As a Background Service

#### Using nohup

```bash
nohup python scripts/run_agent.py > agent.log 2>&1 &
```

#### Using systemd (Linux)

Create `/etc/systemd/system/flux-agent.service`:

```ini
[Unit]
Description=Flux Cost Optimization Agent
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/flux-agent
Environment="FLUX_BACKEND_URL=http://localhost:8001"
ExecStart=/usr/bin/python3 /path/to/flux-agent/scripts/run_agent.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable flux-agent
sudo systemctl start flux-agent
sudo systemctl status flux-agent
```

#### Using Docker

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY agent/ ./agent/
COPY scripts/ ./scripts/

ENV FLUX_BACKEND_URL=http://host.docker.internal:8001

CMD ["python", "scripts/run_agent.py"]
```

Build and run:

```bash
docker build -t flux-agent .
docker run -d --name flux-agent \
  --restart unless-stopped \
  -v /var/run/docker.sock:/var/run/docker.sock \
  flux-agent
```

## How It Works

### Execution Flow

```
1. Scheduler triggers collection
   ↓
2. Collectors gather data
   - SystemCollector → psutil
   - DockerCollector → Docker API
   - ProcessCollector → psutil processes
   ↓
3. Normalizers transform to Resource model
   - SystemNormalizer
   - DockerNormalizer
   - ProcessNormalizer
   ↓
4. HTTPSender sends payload to backend
   - Retries with exponential backoff
   - Timeout handling
   ↓
5. Backend returns analysis
   ↓
6. Agent logs summary
```

### Resource Model

Every collected metric is normalized to this format:

```python
{
  "id": "unique-id",
  "kind": "compute | storage | container | process",
  "state": "running | stopped | unused | unattached",
  "age_days": 45.0,
  "monthly_cost": 150.0,
  "cpu_util": 3.5,      # optional
  "size_gb": 500.0,     # optional
  "name": "resource-name"
}
```

## Monitoring

### Logs

Agent uses structured logging:

```
2025-12-29 22:45:00 - flux-agent - INFO - Starting data collection cycle
2025-12-29 22:45:01 - flux-agent - INFO - System metrics collected successfully
2025-12-29 22:45:02 - flux-agent - INFO - Collected 3 containers, 15 images
2025-12-29 22:45:03 - flux-agent - INFO - Collected 145 processes
2025-12-29 22:45:04 - flux-agent - INFO - Normalized 23 total resources
2025-12-29 22:45:05 - flux-agent - INFO - Sending 23 resources to backend
2025-12-29 22:45:06 - flux-agent - INFO - Analysis complete: $435.00 total, $292.50 savings
```

### Health Checks

Check if agent is running:

```bash
ps aux | grep "run_agent.py"
```

Check backend connectivity:

```bash
curl http://localhost:8001/api/cost/health
```

## Troubleshooting

### Docker Not Available

If Docker is not installed:
```
WARNING - Docker not available: Error while fetching server API version
```

**Solution**: Agent continues working, just skips Docker collection.

### Connection Refused

```
ERROR - Request failed: Connection refused
```

**Solutions**:
1. Verify backend is running: `curl http://localhost:8001/api/cost/health`
2. Check `FLUX_BACKEND_URL` environment variable
3. Check firewall rules

### Permission Denied

```
ERROR - Failed to collect processes: Access denied
```

**Solution**: Some system metrics require elevated privileges:
```bash
sudo python scripts/run_agent.py
```

### High Resource Usage

If agent consumes too much CPU/memory:

1. Increase collection interval:
   ```bash
   export FLUX_COLLECTION_INTERVAL="600"  # 10 minutes
   ```

2. Reduce process scanning:
   Edit `agent/config.py`:
   ```python
   PROCESS_MIN_AGE_DAYS = 7.0  # Only track week-old processes
   ```

## Security

### What Agent NEVER Does

❌ Store credentials  
❌ Upload data to cloud  
❌ Modify system resources  
❌ Make changes to Docker containers  
❌ Execute commands  
❌ Install software  

### What Agent ONLY Does

✅ Read system metrics (psutil)  
✅ Query Docker API (read-only)  
✅ Send data to YOUR backend  
✅ Log to console/file  

### Network Access

Agent only communicates with:
- **Your Flux backend** (configurable URL)
- **Local Docker socket** (if Docker installed)

No external API calls, no telemetry, no tracking.

## Advanced Usage

### Custom Collectors

Create `agent/collectors/my_collector.py`:

```python
class MyCollector:
    def collect(self):
        # Your collection logic
        return {"custom_data": [...]}
```

Register in `agent/main.py`:

```python
from agent.collectors.my_collector import MyCollector

class FluxAgent:
    def __init__(self):
        # ... existing collectors
        self.my_collector = MyCollector()
    
    def collect_and_send(self):
        my_data = self.my_collector.collect()
        # ... normalize and send
```

### Custom Normalizers

Create `agent/normalizer/my_normalizer.py`:

```python
from typing import List
from agent.models.resource import Resource

class MyNormalizer:
    def normalize(self, data: dict) -> List[Resource]:
        resources = []
        # Transform your data to Resource model
        return resources
```

## Performance

### Typical Resource Usage

- **CPU**: < 1% average
- **Memory**: ~50-100 MB
- **Network**: ~1-5 KB per collection cycle
- **Disk**: Minimal (logs only)

### Collection Times

- System metrics: ~10ms
- Docker data: ~50-100ms (depends on container count)
- Process data: ~100-200ms (depends on process count)
- **Total**: < 500ms per cycle

## FAQ

**Q: Does agent need root/admin access?**  
A: Not required, but some metrics need elevated privileges.

**Q: Can I run multiple agents?**  
A: Yes! Each agent sends data independently.

**Q: What if backend is down?**  
A: Agent retries with backoff, then skips and logs error.

**Q: Does it work on Windows?**  
A: Yes, psutil is cross-platform. Docker collection works if Docker Desktop installed.

**Q: Can I disable Docker collection?**  
A: Yes, simply don't install `docker` Python package, or modify collector logic.

**Q: How accurate are cost estimates?**  
A: They're configurable approximations. Adjust in `agent/config.py` for your cloud provider.

## Next Steps

1. **Run in test mode**: `python scripts/run_agent.py --once`
2. **Check logs**: Verify data collection works
3. **View in dashboard**: Open frontend to see analysis
4. **Deploy as service**: Use systemd or Docker for production
5. **Customize**: Adjust thresholds and cost estimates

## Support

For issues:
1. Check logs for errors
2. Verify backend is accessible
3. Test with `--once` flag
4. Review collector code in `agent/collectors/`

**Remember**: Agent is fully local, no external dependencies, works forever for free.
