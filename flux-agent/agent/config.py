import os
from pathlib import Path


class AgentConfig:
    """Agent configuration."""
    
    # Backend
    BACKEND_URL: str = os.getenv("FLUX_BACKEND_URL", "http://localhost:8001")
    ANALYZE_ENDPOINT: str = "/api/cost/analyze"
    
    # Collection intervals
    COLLECTION_INTERVAL_SECONDS: int = int(os.getenv("FLUX_COLLECTION_INTERVAL", "300"))  # 5 minutes
    
    # Retry configuration
    MAX_RETRIES: int = 3
    RETRY_BACKOFF_SECONDS: int = 2
    REQUEST_TIMEOUT_SECONDS: int = 30
    
    # Cost estimation (monthly USD)
    COMPUTE_COST_PER_UNIT: float = 50.0
    STORAGE_COST_PER_GB: float = 0.10
    CONTAINER_COST_PER_UNIT: float = 30.0
    PROCESS_COST_PER_UNIT: float = 10.0
    
    # Thresholds
    DISK_SIZE_THRESHOLD_GB: float = 10.0  # Min size to report
    PROCESS_MIN_AGE_DAYS: float = 1.0  # Min age to report


config = AgentConfig()
