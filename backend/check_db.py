from app.models.database import SessionLocal
from app.models.models import Comment

db = SessionLocal()

# Cari comment yang mengandung 'bet 2rb'
comments = db.query(Comment).filter(Comment.text.ilike('%bet 2rb%')).all()

print(f'Total comments dengan bet 2rb: {len(comments)}')
for comment in comments:
    print(f'\n--- Comment ID: {comment.id} ---')
    print(f'Author: {comment.author}')
    print(f'Text: {comment.text}')
    print(f'Prediction: {comment.prediction}')
    print(f'Moderation Status: {comment.moderation_status}')
    print(f'Risk Score: {comment.risk_score}')
    print(f'Confidence Score: {comment.confidence_score}')

# Also search for the specific author
comments2 = db.query(Comment).filter(Comment.author.ilike('%Michael%')).all()
print(f'\n\nTotal comments dari Michael: {len(comments2)}')
for i, comment in enumerate(comments2[:5]):
    print(f'\n--- Comment {i+1} ---')
    print(f'Author: {comment.author}')
    print(f'Text: {comment.text[:80]}...')
    print(f'Prediction: {comment.prediction}')
    print(f'Risk Score: {comment.risk_score}')

db.close()
