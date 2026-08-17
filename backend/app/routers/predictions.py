import logging
from fastapi import APIRouter, HTTPException
from app.schemas.comment import PredictionRequest, PredictionResponse
from app.services.prediction_service import PredictionService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/predictions", tags=["predictions"])


@router.post("/predict", response_model=PredictionResponse)
async def predict_comment(request: PredictionRequest):
    """
    Predict if a comment is safe or contains gambling promotion.
    
    This endpoint takes a YouTube comment text and returns:
    - prediction: SAFE or SUSPECTED_PROMOTION
    - confidence_score: Raw decision score from the model (not probability)
    - risk_score: Normalized score between 0 and 1
    - is_promotion: Boolean flag
    """
    try:
        if not request.text or len(request.text.strip()) == 0:
            raise HTTPException(status_code=400, detail="Comment text cannot be empty")
        
        # Make prediction
        prediction, confidence_score = PredictionService.predict(request.text)
        
        # Determine if it's a promotion
        is_promotion = prediction == "SUSPECTED_PROMOTION"
        
        # Calculate risk score (normalize if needed)
        risk_score = None
        if confidence_score is not None:
            # LinearSVC decision_function returns a raw score
            # Normalize using sigmoid function
            risk_score = 1 / (1 + pow(2.718, -confidence_score))
        
        return PredictionResponse(
            text=request.text,
            prediction=prediction,
            confidence_score=confidence_score,
            risk_score=risk_score,
            is_promotion=is_promotion,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
