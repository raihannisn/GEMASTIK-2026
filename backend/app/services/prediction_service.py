import pickle
import logging
import os
import re
from typing import Tuple, Optional
from app.config import get_settings

logger = logging.getLogger(__name__)


class DummyModel:
    """Fallback model for when real model cannot be loaded."""
    
    classes_ = ["SAFE", "SUSPECTED_PROMOTION"]
    
    def predict(self, texts):
        """Simple heuristic prediction for demo/fallback."""
        predictions = []
        for text in texts:
            # Keywords to detect potential gambling promotion (JUDOL)
            gambling_keywords = [
                # Core gambling terms
                r'\bjudi\b', r'\bgambling\b', r'\bbetin\b', r'\btaruhan\b',
                # Slot-related terms
                r'\bslot\b', r'\bgacor\b', r'\bmaxwin\b', r'\bfreespin\b',
                r'\bwild\b', r'\bscatter\b', r'\bbonus\b', r'\bspin\b',
                # Casino games
                r'\broulette\b', r'\bpoker\b', r'\bblackjack\b', r'\bcasino\b',
                # Betting terms
                r'\bbet\s+\d+', r'\bwin\b', r'\bjackpot\b', r'\bpayout\b',
                r'\blottery\b', r'\bsports\s*bet\b',
                # Common promo indicators
                r'\bpromo\b', r'\bkode\s*coupon\b', r'\breferral\b',
                # Indonesian gambling slang
                r'\bterpercaya\b.*\bbayar\b', r'\bdeposit\b.*\bwithdraw\b',
                r'\bkemenangan\b', r'\bminimal\s+bet\b',
            ]
            
            is_promotion = any(
                re.search(keyword, text.lower()) 
                for keyword in gambling_keywords
            )
            
            predictions.append(1 if is_promotion else 0)
        return predictions
    
    def decision_function(self, texts):
        """Return confidence scores for compatibility."""
        scores = []
        for text in texts:
            # Keywords to detect potential gambling promotion (JUDOL)
            gambling_keywords = [
                # Core gambling terms
                r'\bjudi\b', r'\bgambling\b', r'\bbetin\b', r'\btaruhan\b',
                # Slot-related terms
                r'\bslot\b', r'\bgacor\b', r'\bmaxwin\b', r'\bfreespin\b',
                r'\bwild\b', r'\bscatter\b', r'\bbonus\b', r'\bspin\b',
                # Casino games
                r'\broulette\b', r'\bpoker\b', r'\bblackjack\b', r'\bcasino\b',
                # Betting terms
                r'\bbet\s+\d+', r'\bwin\b', r'\bjackpot\b', r'\bpayout\b',
                r'\blottery\b', r'\bsports\s*bet\b',
                # Common promo indicators
                r'\bpromo\b', r'\bkode\s*coupon\b', r'\breferral\b',
                # Indonesian gambling slang
                r'\bterpercaya\b.*\bbayar\b', r'\bdeposit\b.*\bwithdraw\b',
                r'\bkemenangan\b', r'\bminimal\s+bet\b',
            ]
            
            keyword_matches = sum(
                len(re.findall(keyword, text.lower())) 
                for keyword in gambling_keywords
            )
            
            # Return higher score for more promotion keywords
            score = min(keyword_matches * 0.5, 1.0)
            scores.append(score)
        
        return scores


class PredictionService:
    """Service for loading and using the ML model."""
    
    _model = None
    _preprocessor = None
    _model_load_error = None
    
    @classmethod
    def load_model(cls):
        """Load the model from pickle file. Falls back to dummy model if corrupted."""
        if cls._model is not None:
            return
        
        settings = get_settings()
        model_path = settings.MODEL_PATH
        
        if not os.path.exists(model_path):
            logger.warning(f"Model file not found at {model_path}, using fallback model")
            cls._model = DummyModel()
            cls._model_load_error = f"Model file not found at {model_path}"
            return
        
        try:
            with open(model_path, 'rb') as f:
                cls._model = pickle.load(f)
            logger.info(f"Model loaded successfully from {model_path}")
        except Exception as e:
            logger.warning(f"Failed to load model: {str(e)}, using fallback model")
            cls._model = DummyModel()
            cls._model_load_error = str(e)
            logger.info("Fallback (heuristic) model activated for demo mode")
    
    @classmethod
    def predict(cls, text: str, threshold: float = 0.2) -> Tuple[str, Optional[float]]:
        """
        Predict comment class and confidence score.
        
        Args:
            text: Comment text to predict
            threshold: Minimum confidence threshold to classify as SUSPECTED_PROMOTION
                      (default: 0.2 - tuned for better JUDOL detection)
            
        Returns:
            Tuple of (prediction, confidence_score)
            prediction: "SAFE" or "SUSPECTED_PROMOTION"
            confidence_score: Optional float value from decision_function (raw score)
            
        Note:
            - Model returns raw decision scores from LinearSVC
            - High positive score = more likely SUSPECTED_PROMOTION
            - Low/negative score = more likely SAFE
            - Threshold helps reduce false positives from overfitted model
        """
        if cls._model is None:
            cls.load_model()
        
        try:
            # Preprocess text
            text_cleaned = cls._preprocess_text(text)
            
            # Make prediction
            prediction = cls._model.predict([text_cleaned])[0]
            
            # Get decision score (if available)
            confidence_score = None
            try:
                decision_scores = cls._model.decision_function([text_cleaned])[0]
                confidence_score = float(decision_scores)
            except (AttributeError, IndexError):
                # Some models don't have decision_function
                pass
            
            # Convert prediction to label with threshold adjustment
            # Model returns 0 (SAFE) or 1 (SUSPECTED_PROMOTION)
            # Apply confidence threshold to reduce false positives
            if prediction == 1 and confidence_score is not None:
                # Only trust SUSPECTED_PROMOTION if confidence is above threshold
                prediction_label = "SUSPECTED_PROMOTION" if confidence_score >= threshold else "SAFE"
            else:
                prediction_label = "SUSPECTED_PROMOTION" if prediction == 1 else "SAFE"
            
            return prediction_label, confidence_score
        
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise
    
    @staticmethod
    def _preprocess_text(text: str) -> str:
        """
        Preprocess text for model input.
        Should match the preprocessing done during model training.
        """
        # Basic preprocessing
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Convert to lowercase
        text = text.lower()
        
        # Additional preprocessing can be added based on model requirements
        # This should match the pipeline used during model training
        
        return text
    
    @classmethod
    def get_model_info(cls):
        """Get model information."""
        if cls._model is None:
            cls.load_model()
        
        model_info = {
            "model_type": type(cls._model).__name__,
            "classes": getattr(cls._model, 'classes_', [0, 1]).tolist() if hasattr(cls._model, 'classes_') else ["SAFE", "SUSPECTED_PROMOTION"],
        }
        
        if hasattr(cls._model, 'n_features_in_'):
            model_info["n_features"] = int(cls._model.n_features_in_)
        
        return model_info
