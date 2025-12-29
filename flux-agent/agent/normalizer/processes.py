from typing import List
from agent.models.resource import Resource
from agent.utils.time import days_since
from agent.utils.ids import generate_id
from agent.config import config
import logging

logger = logging.getLogger(__name__)


class ProcessNormalizer:
    """Normalizes process data to Resource model."""
    
    def normalize(self, processes: list) -> List[Resource]:
        """Convert process data to resources."""
        resources = []
        
        for proc in processes:
            try:
                age = days_since(proc["create_time"])
                
                # Only include processes older than threshold
                if age < config.PROCESS_MIN_AGE_DAYS:
                    continue
                
                resources.append(Resource(
                    id=generate_id("proc"),
                    kind="process",
                    state="running",
                    age_days=age,
                    monthly_cost=config.PROCESS_COST_PER_UNIT,
                    cpu_util=proc.get("cpu_percent", 0.0),
                    size_gb=None,
                    name=proc.get("name", "unknown")
                ))
            except Exception as e:
                logger.warning(f"Failed to normalize process: {e}")
        
        return resources
