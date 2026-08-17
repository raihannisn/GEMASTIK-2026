"""
Full re-classification untuk semua comments dengan confidence_score = 0.0
Ini akan melakukan prediksi ulang dengan model yang benar
"""
from app.models.database import SessionLocal
from app.models.models import Comment, ModerationStatus
from app.services.prediction_service import PredictionService

db = SessionLocal()

# Load model
PredictionService.load_model()
print(f"Model loaded: {type(PredictionService._model).__name__}")
print()

# Query all comments with confidence_score = 0.0 (old model)
old_comments = db.query(Comment).filter(
    Comment.confidence_score == 0.0
).all()

print(f"Total comments to re-classify: {len(old_comments)}")
print("="*80)

corrected_count = 0
total_suspected = 0

# Re-classify each comment
for i, comment in enumerate(old_comments):
    # Make prediction with current model
    prediction, confidence_score = PredictionService.predict(comment.text)
    
    # Check if prediction changed
    old_prediction = comment.prediction
    new_prediction = ModerationStatus.SUSPECTED_PROMOTION if prediction == "SUSPECTED_PROMOTION" else ModerationStatus.SAFE
    
    if new_prediction != old_prediction:
        corrected_count += 1
        print(f"\n[{i+1}/{len(old_comments)}] ❌ CORRECTED:")
        print(f"  Author: {comment.author}")
        print(f"  Text: {comment.text[:70]}...")
        print(f"  Old: {old_prediction} → New: {new_prediction}")
        print(f"  Confidence: {confidence_score:.4f}")
        
        # Update comment
        comment.prediction = new_prediction
        comment.moderation_status = new_prediction
        comment.confidence_score = confidence_score
        
        # Calculate risk score
        if confidence_score is not None:
            risk_score = 1 / (1 + pow(2.718, -confidence_score))
            comment.risk_score = risk_score
        
        if new_prediction == ModerationStatus.SUSPECTED_PROMOTION:
            total_suspected += 1
    
    # Print progress every 100 comments
    if (i + 1) % 100 == 0:
        print(f"\n... processed {i+1}/{len(old_comments)} comments ...")

print("\n" + "="*80)
print(f"\nSummary:")
print(f"  Total re-classified: {len(old_comments)}")
print(f"  Predictions changed: {corrected_count}")
print(f"  Now marked as SUSPECTED_PROMOTION: {total_suspected}")

if corrected_count > 0:
    print("\n💾 Committing changes to database...")
    db.commit()
    print("✅ Database updated successfully!")
else:
    print("\n✅ All comments are correctly classified!")
    db.rollback()

db.close()
