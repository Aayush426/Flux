import logging
from typing import Dict, Any, List

try:
    import docker
    DOCKER_AVAILABLE = True
except ImportError:
    DOCKER_AVAILABLE = False

logger = logging.getLogger(__name__)


class DockerCollector:
    """Collects Docker container and image data."""
    
    def __init__(self):
        self.client = None
        if DOCKER_AVAILABLE:
            try:
                self.client = docker.from_env()
                self.client.ping()
                logger.info("Docker client initialized successfully")
            except Exception as e:
                logger.warning(f"Docker not available: {e}")
                self.client = None
    
    def collect(self) -> Dict[str, Any]:
        """Collect Docker metrics."""
        if not self.client:
            logger.debug("Docker client not available, skipping collection")
            return {"containers": [], "images": []}
        
        try:
            data = {
                "containers": self._collect_containers(),
                "images": self._collect_images(),
            }
            logger.info(f"Collected {len(data['containers'])} containers, {len(data['images'])} images")
            return data
        except Exception as e:
            logger.error(f"Failed to collect Docker metrics: {e}")
            return {"containers": [], "images": []}
    
    def _collect_containers(self) -> List[Dict[str, Any]]:
        """Collect container information."""
        containers = []
        for container in self.client.containers.list(all=True):
            try:
                containers.append({
                    "id": container.id[:12],
                    "name": container.name,
                    "status": container.status,
                    "image": container.image.tags[0] if container.image.tags else "unknown",
                    "created": container.attrs.get("Created"),
                    "state": container.attrs.get("State", {}),
                })
            except Exception as e:
                logger.warning(f"Failed to get container info: {e}")
                continue
        return containers
    
    def _collect_images(self) -> List[Dict[str, Any]]:
        """Collect image information."""
        images = []
        for image in self.client.images.list():
            try:
                images.append({
                    "id": image.id[:12],
                    "tags": image.tags,
                    "size_bytes": image.attrs.get("Size", 0),
                    "created": image.attrs.get("Created"),
                })
            except Exception as e:
                logger.warning(f"Failed to get image info: {e}")
                continue
        return images
