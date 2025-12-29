import psutil
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class SystemCollector:
    """Collects local system metrics using psutil."""
    
    def collect(self) -> Dict[str, Any]:
        """Collect system-level metrics."""
        try:
            data = {
                "cpu": self._collect_cpu(),
                "memory": self._collect_memory(),
                "disk": self._collect_disk(),
            }
            logger.info("System metrics collected successfully")
            return data
        except Exception as e:
            logger.error(f"Failed to collect system metrics: {e}")
            return {}
    
    def _collect_cpu(self) -> Dict[str, Any]:
        """Collect CPU metrics."""
        return {
            "percent": psutil.cpu_percent(interval=1),
            "count": psutil.cpu_count(),
        }
    
    def _collect_memory(self) -> Dict[str, Any]:
        """Collect memory metrics."""
        mem = psutil.virtual_memory()
        return {
            "total_gb": mem.total / (1024 ** 3),
            "used_gb": mem.used / (1024 ** 3),
            "percent": mem.percent,
        }
    
    def _collect_disk(self) -> List[Dict[str, Any]]:
        """Collect disk metrics."""
        disks = []
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disks.append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "total_gb": usage.total / (1024 ** 3),
                    "used_gb": usage.used / (1024 ** 3),
                    "percent": usage.percent,
                })
            except PermissionError:
                continue
        return disks
