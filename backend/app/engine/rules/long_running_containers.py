from typing import List
from app.domain.models import Resource, Finding
from app.core.config import settings


class LongRunningContainersRule:
    """Detects long-running containers that may be forgotten."""
    
    def evaluate(self, resources: List[Resource]) -> List[Finding]:
        findings = []
        
        for resource in resources:
            if resource.kind != "container":
                continue
            
            if resource.state == "running" and resource.age_days >= settings.LONG_RUNNING_THRESHOLD:
                severity = "high" if resource.age_days > 60 else "medium"
                
                findings.append(Finding(
                    resource_id=resource.id,
                    resource_kind=resource.kind,
                    issue_type="long_running_container",
                    severity=severity,
                    description=f"Container running for {resource.age_days:.0f} days without restart",
                    potential_savings_monthly=resource.monthly_cost * 0.7,
                    confidence=0.75,
                    recommendation="Review if this container is still needed. Long-running containers may indicate forgotten dev environments or test setups.",
                    rule_triggered="LongRunningContainersRule"
                ))
        
        return findings
