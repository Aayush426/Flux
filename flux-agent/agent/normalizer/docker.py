from typing import List
from datetime import datetime
from agent.models.resource import Resource
from agent.utils.time import days_since
from agent.utils.ids import generate_id
from agent.config import config
import logging

logger = logging.getLogger(__name__)


class DockerNormalizer:
    """Normalizes Docker data to Resource model."""
    
    def normalize(self, docker_data: dict) -> List[Resource]:
        """Convert Docker data to resources."""
        resources = []
        
        # Normalize containers
        for container in docker_data.get("containers", []):
            try:
                created_str = container.get("created")
                created_timestamp = self._parse_docker_timestamp(created_str)
                age = days_since(created_timestamp) if created_timestamp else 1.0
                
                state = "running" if container.get("status") == "running" else "stopped"
                
                resources.append(Resource(
                    id=container["id"],
                    kind="container",
                    state=state,
                    age_days=age,
                    monthly_cost=config.CONTAINER_COST_PER_UNIT if state == "running" else 0.0,
                    cpu_util=None,
                    size_gb=None,
                    name=container.get("name", "unknown")
                ))
            except Exception as e:
                logger.warning(f"Failed to normalize container: {e}")
        
        return resources
    
    def _parse_docker_timestamp(self, timestamp_str: str) -> float:
        """Parse Docker's timestamp format."""
        if not timestamp_str:
            return 0.0
        
        try:
            # Docker uses ISO format
            dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            return dt.timestamp()
        except Exception as e:
            logger.warning(f"Failed to parse timestamp {timestamp_str}: {e}")
            return 0.0
