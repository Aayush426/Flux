import os
from pathlib import Path


class Settings:
    """Application settings."""
    
    # Paths
    ROOT_DIR: Path = Path(__file__).parent.parent.parent
    MODEL_DIR: Path = ROOT_DIR / "app" / "models"
    
    # ML Configuration
    ML_MODEL_PATH: Path = MODEL_DIR / "cost_model.joblib"
    ML_ENABLED: bool = True
    ML_FALLBACK_CONFIDENCE: float = 0.5
    
    # Rule Engine
    IDLE_CPU_THRESHOLD: float = 10.0  # percent
    IDLE_AGE_THRESHOLD: int = 7  # days
    LONG_RUNNING_THRESHOLD: int = 30  # days
    OVERPROVISIONED_DISK_THRESHOLD: float = 100.0  # GB
    ZOMBIE_PROCESS_AGE_THRESHOLD: int = 14  # days
    
    # Cost Estimates (monthly USD)
    COMPUTE_COST_PER_UNIT: float = 50.0
    STORAGE_COST_PER_GB: float = 0.10
    CONTAINER_COST_PER_UNIT: float = 30.0
    PROCESS_COST_PER_UNIT: float = 10.0
    
    # MongoDB
    MONGO_URL: str = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    DB_NAME: str = os.environ.get('DB_NAME', 'test_database')
    
    # CORS
    CORS_ORIGINS: str = os.environ.get('CORS_ORIGINS', '*')


settings = Settings()
