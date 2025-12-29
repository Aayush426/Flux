import schedule
import time
import logging
from typing import Callable

logger = logging.getLogger(__name__)


class Scheduler:
    """Manages periodic task execution."""
    
    def __init__(self):
        self.jobs = []
    
    def add_job(self, func: Callable, interval_seconds: int):
        """Add a periodic job."""
        schedule.every(interval_seconds).seconds.do(func)
        logger.info(f"Scheduled job {func.__name__} every {interval_seconds} seconds")
    
    def run(self):
        """Run the scheduler loop."""
        logger.info("Scheduler started")
        
        while True:
            try:
                schedule.run_pending()
                time.sleep(1)
            except KeyboardInterrupt:
                logger.info("Scheduler stopped by user")
                break
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                time.sleep(5)
