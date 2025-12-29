from typing import List
from app.domain.models import Resource, Finding


class UnattachedStorageRule:
    """Detects unattached storage volumes."""
    
    def evaluate(self, resources: List[Resource]) -> List[Finding]:
        findings = []
        
        for resource in resources:
            if resource.kind != "storage":
                continue
            
            if resource.state == "unattached":
                findings.append(Finding(
                    resource_id=resource.id,
                    resource_kind=resource.kind,
                    issue_type="unattached_storage",
                    severity="high",
                    description=f"Storage volume unattached for {resource.age_days:.0f} days ({resource.size_gb:.1f} GB)",
                    potential_savings_monthly=resource.monthly_cost,
                    confidence=1.0,
                    recommendation="Delete this unattached volume if no longer needed. Create a snapshot before deletion if data may be required.",
                    rule_triggered="UnattachedStorageRule"
                ))
        
        return findings
