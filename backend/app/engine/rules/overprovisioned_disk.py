from typing import List
from app.domain.models import Resource, Finding
from app.core.config import settings


class OverprovisionedDiskRule:
    """Detects overprovisioned disk space."""
    
    def evaluate(self, resources: List[Resource]) -> List[Finding]:
        findings = []
        
        for resource in resources:
            if resource.kind != "storage":
                continue
            
            if resource.state == "running" and resource.size_gb is not None:
                if resource.size_gb > settings.OVERPROVISIONED_DISK_THRESHOLD:
                    findings.append(Finding(
                        resource_id=resource.id,
                        resource_kind=resource.kind,
                        issue_type="overprovisioned_disk",
                        severity="medium",
                        description=f"Storage volume has {resource.size_gb:.1f} GB allocated",
                        potential_savings_monthly=resource.monthly_cost * 0.3,
                        confidence=0.65,
                        recommendation="Review actual disk usage and consider downsizing. Large allocations often indicate overprovisioning.",
                        rule_triggered="OverprovisionedDiskRule"
                    ))
        
        return findings
