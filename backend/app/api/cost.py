from fastapi import APIRouter, HTTPException
from app.domain.models import AnalysisRequest, AnalysisResponse
from app.engine.executor import AnalysisExecutor
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/cost", tags=["cost"])

# Initialize executor at module level
executor = AnalysisExecutor()


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_cost(request: AnalysisRequest) -> AnalysisResponse:
    """
    Analyze resources for cost optimization opportunities.
    
    Accepts normalized resource data from the Flux agent and returns:
    - Summary of total costs and potential savings
    - Detailed findings with confidence scores
    - Actionable recommendations
    """
    try:
        logger.info(f"Received analysis request with {len(request.resources)} resources")
        
        if not request.resources:
            raise HTTPException(status_code=400, detail="No resources provided")
        
        # Execute analysis
        response = executor.analyze(request.resources)
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "flux-backend"}
