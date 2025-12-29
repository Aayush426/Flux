import logging
from typing import List
from app.domain.models import Resource, Finding, Summary, AnalysisResponse
from app.engine.rules import RuleEngine
from app.engine.ml_inference import MLInferenceEngine

logger = logging.getLogger(__name__)


class AnalysisExecutor:
    """Orchestrates rule execution, ML inference, and response generation."""
    
    def __init__(self):
        self.rule_engine = RuleEngine()
        self.ml_engine = MLInferenceEngine()
    
    def analyze(self, resources: List[Resource]) -> AnalysisResponse:
        """Execute complete analysis pipeline."""
        logger.info(f"Starting analysis for {len(resources)} resources")
        
        # Step 1: Execute rules
        findings = self.rule_engine.execute(resources)
        logger.info(f"Rules generated {len(findings)} findings")
        
        # Step 2: Apply ML confidence scoring
        findings = self.ml_engine.compute_confidence(findings, resources)
        logger.info("ML confidence scoring applied")
        
        # Step 3: Compute summary
        summary = self._compute_summary(resources, findings)
        
        # Step 4: Build response
        response = AnalysisResponse(
            summary=summary,
            findings=findings,
            total_findings=len(findings)
        )
        
        logger.info(f"Analysis complete: ${summary.potential_monthly_savings:.2f} potential savings")
        return response
    
    def _compute_summary(self, resources: List[Resource], findings: List[Finding]) -> Summary:
        """Compute summary metrics."""
        total_cost = sum(r.monthly_cost for r in resources)
        total_savings = sum(f.potential_savings_monthly for f in findings)
        high_confidence_savings = sum(
            f.potential_savings_monthly for f in findings if f.confidence >= 0.8
        )
        
        waste_percentage = (total_savings / total_cost * 100) if total_cost > 0 else 0.0
        
        return Summary(
            total_resources=len(resources),
            total_monthly_cost=total_cost,
            potential_monthly_savings=total_savings,
            waste_percentage=waste_percentage,
            high_confidence_savings=high_confidence_savings
        )
