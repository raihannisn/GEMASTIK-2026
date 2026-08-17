"""
Full re-classification dengan model baru yang sudah improved
"""
from app.models.database import SessionLocal
from app.models.models import Comment, ModerationStatus
from app.services.prediction_service import PredictionService

db = SessionLocal()

# Load model (sudah trained dengan train_model_improved.py)
PredictionService.load_model()
print(f"Model loaded: {type(PredictionService._model).__name__}")
print("="*80)

# Get all comments
comments = db.query(Comment).all()

print(f"Re-classifying {len(comments)} comments with improved model...\n")

safe_count = 0
suspected_count = 0
changes = 0

for i, comment in enumerate(comments):
    old_status = comment.prediction
    
    # Re-predict with new model
    prediction, confidence_score = PredictionService.predict(comment.text, threshold=0.2)
    new_status = ModerationStatus.SUSPECTED_PROMOTION if prediction == "SUSPECTED_PROMOTION" else ModerationStatus.SAFE
    
    # Update if changed
    if new_status != old_status:
        changes += 1
        print(f"[{i+1}/{len(comments)}] CHANGED: ID {comment.id}")
        print(f"  Text: {comment.text[:60]}...")
        print(f"  Old: {old_status} -> New: {new_status}")
        print(f"  Confidence: {confidence_score:.4f}")
    
    # Update comment
    comment.prediction = new_status
    comment.moderation_status = new_status
    comment.confidence_score = confidence_score
    
    # Calculate risk score
    if confidence_score is not None:
        risk_score = 1 / (1 + pow(2.718, -confidence_score))
        comment.risk_score = risk_score
    
    # Count
    if new_status == ModerationStatus.SAFE:
        safe_count += 1
    else:
        suspected_count += 1
    
    # Progress
    if (i + 1) % 100 == 0:
        print(f"\n... processed {i+1}/{len(comments)} ...\n")

print("\n" + "="*80)
print(f"Re-classification Complete:")
print(f"  Total processed: {len(comments)}")
print(f"  Changes made: {changes}")
print(f"  SAFE: {safe_count}")
print(f"  SUSPECTED_PROMOTION: {suspected_count}")
print(f"  Suspected %: {suspected_count/len(comments)*100:.1f}%")

print("\n💾 Saving changes...")
db.commit()
print("✅ Database updated!")

# Verify specific comment
comment_128 = db.query(Comment).filter(Comment.id == 128).first()
if comment_128:
    print(f"\nVerification - Comment ID 128:")
    print(f"  Text: {comment_128.text[:60]}...")
    print(f"  Status: {comment_128.prediction}")
    print(f"  Confidence: {comment_128.confidence_score:.4f}")

db.close()
