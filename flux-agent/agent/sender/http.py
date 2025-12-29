import requests
from typing import Dict, Any
import logging
import time
from agent.config import config
from agent.models.resource import AnalysisPayload

logger = logging.getLogger(__name__)


class HTTPSender:
    """Sends data to backend with retry logic."""
    
    def __init__(self):
        self.backend_url = config.BACKEND_URL
        self.endpoint = config.ANALYZE_ENDPOINT
    
    def send(self, payload: AnalysisPayload) -> Dict[str, Any]:
        """Send payload to backend with retries."""
        url = f"{self.backend_url}{self.endpoint}"
        
        for attempt in range(config.MAX_RETRIES):
            try:
                logger.info(f"Sending {len(payload.resources)} resources to {url} (attempt {attempt + 1})")
                
                response = requests.post(
                    url,
                    json=payload.model_dump(),
                    timeout=config.REQUEST_TIMEOUT_SECONDS,
                    headers={"Content-Type": "application/json"}
                )
                
                response.raise_for_status()
                data = response.json()
                
                logger.info(f"Backend response received: {data.get('total_findings', 0)} findings")
                return data
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Request failed (attempt {attempt + 1}): {e}")
                
                if attempt < config.MAX_RETRIES - 1:
                    backoff = config.RETRY_BACKOFF_SECONDS * (2 ** attempt)
                    logger.info(f"Retrying in {backoff} seconds...")
                    time.sleep(backoff)
                else:
                    logger.error("Max retries reached, giving up")
                    raise
        
        return {}
