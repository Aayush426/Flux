from typing import List
from app.domain.models import Resource, Finding
from app.engine.rules.idle_compute import IdleComputeRule
from app.engine.rules.unattached_storage import UnattachedStorageRule
from app.engine.rules.long_running_containers import LongRunningContainersRule
from app.engine.rules.overprovisioned_disk import OverprovisionedDiskRule
from app.engine.rules.zombie_processes import ZombieProcessesRule


class RuleEngine:
    """Orchestrates all rules."""
    
    def __init__(self):
        self.rules = [
            IdleComputeRule(),
            UnattachedStorageRule(),
            LongRunningContainersRule(),
            OverprovisionedDiskRule(),
            ZombieProcessesRule(),
        ]
    
    def execute(self, resources: List[Resource]) -> List[Finding]:
        """Execute all rules and aggregate findings."""
        all_findings = []
        
        for rule in self.rules:
            findings = rule.evaluate(resources)
            all_findings.extend(findings)
        
        return all_findings
