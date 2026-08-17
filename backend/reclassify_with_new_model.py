"""
Re-classify all database comments with improved model (19k CSV trained)
"""

import pickle
import logging
from sqlalchemy import create_engine, text
import os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

print("\n" + "="*80)
print("RE-CLASSIFYING DATABASE WITH IMPROVED MODEL")
print("="*80 + "\n")

# Load improved model
logger.info("Loading improved model (trained on 19k CSV)...")
with open('./model/model.pkl', 'rb') as f:
    model = pickle.load(f)
logger.info("✓ Model loaded successfully")

# Database connection
db_url = "postgresql://judol_user:judol_password@localhost:5432/judol_db"
logger.info(f"Connecting to database: {db_url.split('@')[1]}")
engine = create_engine(db_url)

# Fetch all comments
logger.info("\nFetching all comments from database...")
with engine.connect() as conn:
    result = conn.execute(text("SELECT COUNT(*) FROM comments"))
    total_comments = result.scalar()
    logger.info(f"Total comments in database: {total_comments}")
    
    # Fetch in batches
    result = conn.execute(text("SELECT id, text FROM comments ORDER BY id"))
    comments = result.fetchall()

logger.info(f"Fetched {len(comments)} comments")

# Process and re-classify
logger.info("\nRe-classifying comments...")
updates = []
confidence_threshold = 0.2

for idx, (comment_id, text) in enumerate(comments):
    if idx % 100 == 0:
        logger.info(f"  Processing {idx}/{len(comments)}...")
    
    # Skip if text is empty
    if not text or str(text).strip() == "":
        continue
    
    # Predict
    pred_prob = model.decision_function([str(text)])[0]
    prediction = model.predict([str(text)])[0]
    confidence = abs(pred_prob)
    
    # Apply threshold
    if confidence < confidence_threshold:
        final_prediction = "SAFE"
    else:
        final_prediction = "SUSPECTED_PROMOTION" if prediction == 1 else "SAFE"
    
    updates.append({
        'id': comment_id,
        'prediction': final_prediction,
        'confidence_score': float(confidence),
        'risk_score': float(confidence) if final_prediction == "SUSPECTED_PROMOTION" else 0.0
    })

logger.info(f"\nProcessed {len(updates)} comments")

# Update database
logger.info("\nUpdating database...")
with engine.connect() as conn:
    for i, update_data in enumerate(updates):
        if i % 100 == 0:
            logger.info(f"  Updating {i}/{len(updates)}...")
        
        query = text("""
            UPDATE comments 
            SET prediction = :prediction,
                confidence_score = :confidence,
                risk_score = :risk
            WHERE id = :id
        """)
        conn.execute(query, {
            'id': update_data['id'],
            'prediction': update_data['prediction'],
            'confidence': update_data['confidence_score'],
            'risk': update_data['risk_score']
        })
    conn.commit()

logger.info("✓ Database updated successfully!")

# Verify results
logger.info("\nVerifying results...")
with engine.connect() as conn:
    result = conn.execute(text("""
        SELECT 
            prediction,
            COUNT(*) as count,
            ROUND(AVG(confidence_score), 3) as avg_confidence
        FROM comments
        GROUP BY prediction
        ORDER BY count DESC
    """))
    
    for row in result:
        logger.info(f"  {row[0]}: {row[1]} comments (avg confidence: {row[2]})")

logger.info("\n" + "="*80)
logger.info("✓ RE-CLASSIFICATION COMPLETE!")
logger.info("="*80)
