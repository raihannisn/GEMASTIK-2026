"""
Remediation script untuk re-klasifikasi comments yang salah
"""
from app.models.database import SessionLocal
from app.models.models import Comment, ModerationStatus
from app.services.prediction_service import PredictionService
import re

db = SessionLocal()

# Load model
PredictionService.load_model()

# Query comments yang potentially salah (SAFE dengan confidence 0.0)
suspicious_comments = db.query(Comment).filter(
    Comment.prediction == ModerationStatus.SAFE,
    Comment.confidence_score == 0.0
).all()

print(f"Found {len(suspicious_comments)} comments potentially misclassified")
print("\n" + "="*80)

# Keyword patterns untuk JUDOL
gambling_keywords = [
    r'\bjudi\b', r'\bgambling\b', r'\bbetin\b', r'\btaruhan\b',
    r'\bslot\b', r'\bgacor\b', r'\bmaxwin\b', r'\bfreespin\b',
    r'\bwild\b', r'\bscatter\b', r'\bbonus\b', r'\bspin\b',
    r'\broulette\b', r'\bpoker\b', r'\bblackjack\b', r'\bcasino\b',
    r'\bbet\s+\d+', r'\bwin\b', r'\bjackpot\b', r'\bpayout\b',
    r'\blottery\b', r'\bsports\s*bet\b',
]

corrected_count = 0
total_to_update = 0

for comment in suspicious_comments:
    # Check if text contains gambling keywords
    has_gambling_keywords = any(
        re.search(keyword, comment.text.lower())
        for keyword in gambling_keywords
    )
    
    if has_gambling_keywords:
        # Re-classify with current model
        prediction, confidence_score = PredictionService.predict(comment.text)
        
        if prediction == "SUSPECTED_PROMOTION":
            print(f"\n❌ MISCLASSIFIED: Comment ID {comment.id}")
            print(f"Author: {comment.author}")
            print(f"Text: {comment.text}")
            print(f"Old: {comment.prediction} (confidence: {comment.confidence_score})")
            print(f"New: {prediction} (confidence: {confidence_score})")
            
            # Update database
            comment.prediction = ModerationStatus.SUSPECTED_PROMOTION
            comment.moderation_status = ModerationStatus.SUSPECTED_PROMOTION
            comment.confidence_score = confidence_score
            
            # Calculate risk score
            if confidence_score is not None:
                risk_score = 1 / (1 + pow(2.718, -confidence_score))
                comment.risk_score = risk_score
            
            corrected_count += 1
            total_to_update += 1

print("\n" + "="*80)
print(f"\nTotal comments to update: {total_to_update}")
print(f"Correct predictions from new model: {corrected_count}")

if corrected_count > 0:
    db.commit()
    print("✅ Database updated successfully!")
else:
    print("No updates needed")

db.close()
