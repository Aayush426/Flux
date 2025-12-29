from typing import List
from app.domain.models import Resource, Finding
from app.core.config import settings


class IdleComputeRule:
    """Detects idle compute resources."""
    
    def evaluate(self, resources: List[Resource]) -> List[Finding]:
        findings = []
        
        for resource in resources:
            if resource.kind != "compute":
                continue
            
            if resource.state != "running":
                continue
            
            # Check if CPU utilization is below threshold
            if resource.cpu_util is not None and resource.cpu_util < settings.IDLE_CPU_THRESHOLD:
                if resource.age_days >= settings.IDLE_AGE_THRESHOLD:
                    findings.append(Finding(
                        resource_id=resource.id,
                        resource_kind=resource.kind,
                        issue_type="idle_compute",
                        severity="high",
                        description=f"Compute resource running with {resource.cpu_util:.1f}% CPU utilization for {resource.age_days:.0f} days",
                        potential_savings_monthly=resource.monthly_cost * 0.9,
                        confidence=0.95,
                        recommendation="Consider stopping or downsizing this resource. It's consuming resources with minimal activity.",
                        rule_triggered="IdleComputeRule"
                    ))
        
        return findings
