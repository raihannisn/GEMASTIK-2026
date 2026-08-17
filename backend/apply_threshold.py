"""
Apply confidence threshold fix to existing database
Converts confidence scores back using the threshold of 0.3
"""
from app.models.database import SessionLocal
from app.models.models import Comment, ModerationStatus

db = SessionLocal()

# Threshold value
CONFIDENCE_THRESHOLD = 0.2  # Lowered from 0.3 for better JUDOL detection

# Get all comments with non-zero confidence scores (re-classified ones)
comments_to_check = db.query(Comment).filter(
    Comment.confidence_score != 0.0
).all()

print(f"Checking {len(comments_to_check)} comments with new threshold: {CONFIDENCE_THRESHOLD}")
print("="*80)

corrected_count = 0

for comment in comments_to_check:
    old_status = comment.moderation_status
    
    # Apply threshold logic
    if comment.confidence_score is not None:
        if comment.confidence_score >= CONFIDENCE_THRESHOLD:
            new_status = ModerationStatus.SUSPECTED_PROMOTION
        else:
            new_status = ModerationStatus.SAFE
    else:
        # If no confidence_score, default to SAFE
        new_status = ModerationStatus.SAFE
    
    # Update if status changed
    if new_status != old_status:
        print(f"\n[CORRECTED] Comment ID {comment.id}")
        print(f"  Author: {comment.author}")
        print(f"  Text: {comment.text[:60]}...")
        print(f"  Confidence: {comment.confidence_score:.4f}")
        print(f"  Status: {old_status} -> {new_status}")
        
        comment.prediction = new_status
        comment.moderation_status = new_status
        corrected_count += 1

print("\n" + "="*80)
print(f"\nTotal corrections: {corrected_count}")

if corrected_count > 0:
    print("Saving changes to database...")
    db.commit()
    print("Database updated successfully!")
else:
    print("All comments already have correct status with threshold!")

# Final statistics
safe = db.query(Comment).filter(Comment.prediction == ModerationStatus.SAFE).count()
suspected = db.query(Comment).filter(Comment.prediction == ModerationStatus.SUSPECTED_PROMOTION).count()

print(f"\nFinal Statistics:")
print(f"  SAFE: {safe}")
print(f"  SUSPECTED_PROMOTION: {suspected}")
print(f"  Total: {safe + suspected}")

db.close()
