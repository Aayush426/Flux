from typing import List
from agent.models.resource import Resource
from agent.utils.time import days_since
from agent.utils.ids import generate_id
from agent.config import config
import logging

logger = logging.getLogger(__name__)


class SystemNormalizer:
    """Normalizes system metrics to Resource model."""
    
    def normalize(self, system_data: dict) -> List[Resource]:
        """Convert system data to resources."""
        resources = []
        
        # Normalize disk resources
        for disk in system_data.get("disk", []):
            try:
                resources.append(Resource(
                    id=generate_id("disk"),
                    kind="storage",
                    state="running",
                    age_days=30.0,  # Assume disk exists for 30 days (no creation time available)
                    monthly_cost=disk["total_gb"] * config.STORAGE_COST_PER_GB,
                    size_gb=disk["total_gb"],
                    cpu_util=None,
                    name=disk["mountpoint"]
                ))
            except Exception as e:
                logger.warning(f"Failed to normalize disk: {e}")
        
        # Normalize compute resource (system itself)
        cpu_data = system_data.get("cpu", {})
        if cpu_data:
            try:
                resources.append(Resource(
                    id=generate_id("compute"),
                    kind="compute",
                    state="running",
                    age_days=30.0,  # Assume 30 days uptime
                    monthly_cost=config.COMPUTE_COST_PER_UNIT,
                    cpu_util=cpu_data.get("percent", 0.0),
                    size_gb=None,
                    name="local-system"
                ))
            except Exception as e:
                logger.warning(f"Failed to normalize compute: {e}")
        
        return resources
