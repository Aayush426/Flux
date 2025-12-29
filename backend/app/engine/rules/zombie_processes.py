from typing import List
from app.domain.models import Resource, Finding
from app.core.config import settings


class ZombieProcessesRule:
    """Detects zombie or stale processes."""
    
    def evaluate(self, resources: List[Resource]) -> List[Finding]:
        findings = []
        
        for resource in resources:
            if resource.kind != "process":
                continue
            
            if resource.state == "running" and resource.age_days >= settings.ZOMBIE_PROCESS_AGE_THRESHOLD:
                findings.append(Finding(
                    resource_id=resource.id,
                    resource_kind=resource.kind,
                    issue_type="zombie_process",
                    severity="low",
                    description=f"Process running for {resource.age_days:.0f} days",
                    potential_savings_monthly=resource.monthly_cost,
                    confidence=0.60,
                    recommendation="Investigate if this long-running process is necessary. It may be consuming resources unnecessarily.",
                    rule_triggered="ZombieProcessesRule"
                ))
        
        return findings
