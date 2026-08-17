"""
Production Model Training Script dengan CSV Dataset (19,864 comments)
Optimized untuk YouTube Comment Classification: SAFE vs JUDOL
"""

import pickle
import logging
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix, accuracy_score
import os
import warnings

warnings.filterwarnings('ignore')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

print("\n" + "="*80)
print("JUDOL COMMENT GUARD - PRODUCTION MODEL TRAINING")
print("="*80 + "\n")

# Load CSV Dataset
logger.info("Loading CSV dataset...")
csv_path = r'C:\Users\raiha\Downloads\19k.csv'
df = pd.read_csv(csv_path)

logger.info(f"Dataset loaded: {len(df)} comments")
logger.info(f"Columns: {list(df.columns)}")

# Data preparation
texts = df['text_clean'].values
labels = df['is_judol'].values

logger.info(f"\nDataset Distribution:")
logger.info(f"  Total examples: {len(texts)}")
logger.info(f"  SAFE (0): {(labels==0).sum()} ({(labels==0).sum()/len(labels)*100:.1f}%)")
logger.info(f"  JUDOL (1): {(labels==1).sum()} ({(labels==1).sum()/len(labels)*100:.1f}%)")

# Handle missing values
texts = [str(text) if pd.notna(text) else "" for text in texts]

# Split train/test (80/20 with stratification)
logger.info("\nTrain/Test Split (80/20 stratified)...")
X_train, X_test, y_train, y_test = train_test_split(
    texts, labels,
    test_size=0.2,
    random_state=42,
    stratify=labels
)

logger.info(f"  Training set: {len(X_train)} examples")
logger.info(f"  Test set: {len(X_test)} examples")

# Create and train pipeline
logger.info("\nBuilding and training model...")
logger.info("  TfidfVectorizer: max_features=2000, ngram_range=(1,2)")
logger.info("  LinearSVC: C=1.0, class_weight='balanced'")

pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(
        max_features=2000,      # Increased from 1000
        ngram_range=(1, 2),
        min_df=2,               # Minimum document frequency
        max_df=0.95,            # Maximum document frequency
        lowercase=True,
        stop_words=None,        # Indonesian text, no English stop words
        token_pattern=r'\b\w+\b'
    )),
    ('svm', LinearSVC(
        C=1.0,
        max_iter=2000,          # Increased iterations
        random_state=42,
        dual=False,
        class_weight='balanced',
        verbose=0
    ))
])

# Train
logger.info("Training in progress...")
pipeline.fit(X_train, y_train)
logger.info("Training complete!")

# Evaluation
logger.info("\n" + "="*80)
logger.info("MODEL EVALUATION")
logger.info("="*80)

# Training score
train_score = pipeline.score(X_train, y_train)
logger.info(f"\nTraining Accuracy: {train_score:.4f} ({train_score*100:.2f}%)")

# Test score
test_score = pipeline.score(X_test, y_test)
logger.info(f"Test Accuracy: {test_score:.4f} ({test_score*100:.2f}%)")

# Detailed metrics
y_pred = pipeline.predict(X_test)
precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary')

logger.info(f"\nDetailed Metrics (Test Set):")
logger.info(f"  Precision: {precision:.4f} (Accuracy of JUDOL predictions)")
logger.info(f"  Recall: {recall:.4f} (Catch rate of actual JUDOL comments)")
logger.info(f"  F1-Score: {f1:.4f} (Balanced metric)")

# Confusion matrix
cm = confusion_matrix(y_test, y_pred)
logger.info(f"\nConfusion Matrix (Test Set):")
logger.info(f"  True Negatives (Correct SAFE): {cm[0, 0]}")
logger.info(f"  False Positives (SAFE -> JUDOL): {cm[0, 1]}")
logger.info(f"  False Negatives (JUDOL -> SAFE): {cm[1, 0]}")
logger.info(f"  True Positives (Correct JUDOL): {cm[1, 1]}")

# Test on specific examples
logger.info("\n" + "="*80)
logger.info("SAMPLE PREDICTIONS (Verification)")
logger.info("="*80)

test_samples = [
    ("Next duo canggung bravy sama jot ya", 0, "SAFE - Regular comment"),
    ("Akhirnya aaaaaaaaaa nemuGaruda Ho ki dapet maxwin bet 2rb", 1, "JUDOL - Clear promotion"),
    ("Lagunya bagus Nino", 0, "SAFE - Simple praise"),
    ("Akhhh cakeppp sihhGaru da Ho ki gacor parah", 1, "JUDOL - Gacor keyword"),
    ("Bonus slot gacor terbukti bayar", 1, "JUDOL - Slot promotion"),
    ("Konten bagus lanjutkan terus", 0, "SAFE - Encouragement"),
    ("Deposit 10rb dapat bonus 100rb", 1, "JUDOL - Deposit offer"),
    ("Terima kasih videonya", 0, "SAFE - Gratitude"),
]

correct = 0
for sample_text, expected, description in test_samples:
    pred = pipeline.predict([sample_text])[0]
    confidence = pipeline.decision_function([sample_text])[0]
    pred_label = "JUDOL" if pred == 1 else "SAFE"
    is_correct = (pred == expected)
    if is_correct:
        correct += 1
    status = "✓" if is_correct else "✗"
    logger.info(f"{status} [{pred_label}] {sample_text[:45]}... (confidence: {confidence:.3f}, {description})")

logger.info(f"\nVerification Score: {correct}/{len(test_samples)} correct")

# Save model
logger.info("\n" + "="*80)
logger.info("SAVING MODEL")
logger.info("="*80)

model_path = "./model/model.pkl"
os.makedirs(os.path.dirname(model_path), exist_ok=True)

with open(model_path, 'wb') as f:
    pickle.dump(pipeline, f)

logger.info(f"\nModel saved to: {model_path}")
logger.info(f"Model type: Pipeline with TfidfVectorizer + LinearSVC")
logger.info(f"Training data: {len(X_train)} comments")
logger.info(f"Test accuracy: {test_score*100:.2f}%")

# Summary
logger.info("\n" + "="*80)
logger.info("TRAINING SUMMARY")
logger.info("="*80)
logger.info(f"""
Training Dataset: 19,864 YouTube comments
  - SAFE comments: 9,932 (50%)
  - JUDOL comments: 9,932 (50%)

Train/Test Split: 80/20 stratified
  - Training: 15,891 comments
  - Testing: 3,973 comments

Model Performance:
  - Training Accuracy: {train_score*100:.2f}%
  - Test Accuracy: {test_score*100:.2f}%
  - Precision: {precision*100:.2f}%
  - Recall: {recall*100:.2f}%
  - F1-Score: {f1*100:.2f}%

Ready for production use!
""")

print("\n✓ Model training complete and saved!")
print("✓ Ready to use in web application!")
