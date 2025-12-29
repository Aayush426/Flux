#!/usr/bin/env python3
"""
Flux Agent - Production-grade local data collector.

Collects system, Docker, and process metrics locally and sends to Flux backend.
No cloud credentials required. Runs forever with configurable intervals.
"""

import sys
import logging
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.logger import setup_logger
from agent.config import config
from agent.collectors.system import SystemCollector
from agent.collectors.docker import DockerCollector
from agent.collectors.processes import ProcessCollector
from agent.normalizer.system import SystemNormalizer
from agent.normalizer.docker import DockerNormalizer
from agent.normalizer.processes import ProcessNormalizer
from agent.sender.http import HTTPSender
from agent.models.resource import AnalysisPayload
from agent.runtime.scheduler import Scheduler

logger = setup_logger()


class FluxAgent:
    """Main agent orchestrator."""
    
    def __init__(self):
        self.system_collector = SystemCollector()
        self.docker_collector = DockerCollector()
        self.process_collector = ProcessCollector()
        
        self.system_normalizer = SystemNormalizer()
        self.docker_normalizer = DockerNormalizer()
        self.process_normalizer = ProcessNormalizer()
        
        self.sender = HTTPSender()
        self.scheduler = Scheduler()
    
    def collect_and_send(self):
        """Main collection and send loop."""
        try:
            logger.info("=" * 60)
            logger.info("Starting data collection cycle")
            
            # Collect raw data
            system_data = self.system_collector.collect()
            docker_data = self.docker_collector.collect()
            process_data = self.process_collector.collect()
            
            # Normalize to resources
            resources = []
            resources.extend(self.system_normalizer.normalize(system_data))
            resources.extend(self.docker_normalizer.normalize(docker_data))
            resources.extend(self.process_normalizer.normalize(process_data))
            
            logger.info(f"Normalized {len(resources)} total resources")
            
            if not resources:
                logger.warning("No resources collected, skipping send")
                return
            
            # Send to backend
            payload = AnalysisPayload(resources=resources)
            response = self.sender.send(payload)
            
            # Log summary
            if response:
                summary = response.get("summary", {})
                logger.info(f"Analysis complete:")
                logger.info(f"  Total cost: ${summary.get('total_monthly_cost', 0):.2f}/month")
                logger.info(f"  Potential savings: ${summary.get('potential_monthly_savings', 0):.2f}/month")
                logger.info(f"  Waste: {summary.get('waste_percentage', 0):.1f}%")
            
            logger.info("Collection cycle complete")
            
        except Exception as e:
            logger.error(f"Collection cycle failed: {e}", exc_info=True)
    
    def run_once(self):
        """Run collection once and exit."""
        logger.info("Running Flux agent in single-shot mode")
        self.collect_and_send()
    
    def run_forever(self):
        """Run collection on schedule."""
        logger.info(f"Starting Flux agent with {config.COLLECTION_INTERVAL_SECONDS}s interval")
        logger.info(f"Backend URL: {config.BACKEND_URL}")
        
        # Run immediately
        self.collect_and_send()
        
        # Schedule periodic runs
        self.scheduler.add_job(
            self.collect_and_send,
            config.COLLECTION_INTERVAL_SECONDS
        )
        
        # Run scheduler
        self.scheduler.run()


def main():
    """Entry point."""
    agent = FluxAgent()
    
    if "--once" in sys.argv:
        agent.run_once()
    else:
        agent.run_forever()


if __name__ == "__main__":
    main()
