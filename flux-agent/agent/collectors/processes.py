import psutil
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


class ProcessCollector:
    """Collects long-running process information."""
    
    def collect(self) -> List[Dict[str, Any]]:
        """Collect process metrics."""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'create_time', 'cpu_percent', 'memory_info']):
                try:
                    info = proc.info
                    processes.append({
                        "pid": info['pid'],
                        "name": info['name'],
                        "create_time": info['create_time'],
                        "cpu_percent": info['cpu_percent'] or 0.0,
                        "memory_mb": info['memory_info'].rss / (1024 ** 2) if info['memory_info'] else 0.0,
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            logger.info(f"Collected {len(processes)} processes")
            return processes
        except Exception as e:
            logger.error(f"Failed to collect processes: {e}")
            return []
