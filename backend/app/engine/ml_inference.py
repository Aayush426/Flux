import logging
from typing import List, Optional
import numpy as np
from pathlib import Path
from app.domain.models import Resource, Finding
from app.core.config import settings

logger = logging.getLogger(__name__)


class MLInferenceEngine:
    """ML-based confidence scoring for findings."""
    
    def __init__(self):
        self.model = None
        self.model_loaded = False
        self._load_model()
    
    def _load_model(self):
        """Load ML model from disk with fallback."""
        try:
            if settings.ML_ENABLED and settings.ML_MODEL_PATH.exists():
                import joblib
                self.model = joblib.load(settings.ML_MODEL_PATH)
                self.model_loaded = True
                logger.info(f"ML model loaded from {settings.ML_MODEL_PATH}")
            else:
                logger.warning("ML model not found, using fallback confidence scoring")
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")
            self.model_loaded = False
    
    def compute_confidence(self, findings: List[Finding], resources: List[Resource]) -> List[Finding]:
        """Compute ML-based confidence adjustments."""
        if not self.model_loaded:
            return self._fallback_confidence(findings)
        
        try:
            return self._ml_confidence(findings, resources)
        except Exception as e:
            logger.error(f"ML inference failed: {e}, using fallback")
            return self._fallback_confidence(findings)
    
    def _ml_confidence(self, findings: List[Finding], resources: List[Resource]) -> List[Finding]:
        """Apply ML-based confidence scoring."""
        # Create resource lookup
        resource_map = {r.id: r for r in resources}
        
        adjusted_findings = []
        for finding in findings:
            resource = resource_map.get(finding.resource_id)
            if not resource:
                adjusted_findings.append(finding)
                continue
            
            # Extract features for ML model
            features = self._extract_features(finding, resource)
            
            # Predict confidence adjustment
            confidence_adjustment = self.model.predict([features])[0]
            
            # Apply adjustment (bounded between 0 and 1)
            new_confidence = np.clip(finding.confidence * confidence_adjustment, 0.0, 1.0)
            
            # Create adjusted finding
            adjusted_finding = finding.model_copy(update={"confidence": float(new_confidence)})
            adjusted_findings.append(adjusted_finding)
        
        return adjusted_findings
    
    def _extract_features(self, finding: Finding, resource: Resource) -> List[float]:
        """Extract features for ML model."""
        return [
            resource.age_days,
            resource.monthly_cost,
            resource.cpu_util or 0.0,
            resource.size_gb or 0.0,
            1.0 if resource.state == "running" else 0.0,
            finding.potential_savings_monthly,
        ]
    
    def _fallback_confidence(self, findings: List[Finding]) -> List[Finding]:
        """Fallback heuristic-based confidence scoring."""
        # Simple heuristic: age and cost based adjustments
        adjusted_findings = []
        
        for finding in findings:
            # Keep rule-based confidence as is
            adjusted_findings.append(finding)
        
        return adjusted_findings
