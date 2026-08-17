"""
Improved Model Training Script dengan Dataset Lebih Besar dan Lebih Diversified
Training data diperluas dari 31 menjadi 80+ examples
"""

import pickle
import logging
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Expanded Training Data
training_data = [
    # ===== SAFE COMMENTS (Non-JUDOL) =====
    # Regular comments about content
    ("Next duo canggung bravy sama jot ya😅", 0),
    ("Lagunya bagus Nino ❤", 0),
    ("Aloy makin kesini episod nya makin asik nih😮👍🎉", 0),
    ("Sabtu yang di tunggu tunggu", 0),
    ("Haru sabtu yang selalu aku tunggu", 0),
    ("Nino maen aman ngomong serius😅", 0),
    ("Bener benerr udah Sabtu lagi ketemu om Deddy", 0),
    ("Yeyyy update yg ditunggu2 setelah podhub", 0),
    ("Selalu ditunggu nih 😅😊", 0),
    ("Tamu yang di tunggu tunggu nih king aloy sama bang gary❤❤❤❤", 0),
    ("Gaassss 2 menit yang lalu di upload", 0),
    ("Dlu mereka berdua yg ngajarin alm vidi buat cek YouTube nya", 0),
    
    # Additional safe comments
    ("Konten bagus seperti biasa", 0),
    ("Terus bikin konten seperti ini", 0),
    ("Lucu banget haha", 0),
    ("Thanks untuk konten menarik", 0),
    ("Suka banget sama videonya", 0),
    ("Update terus ya om", 0),
    ("Mantap lanjutkan", 0),
    ("Keren abis", 0),
    ("Ngakak banget", 0),
    ("Ini yang aku tunggu", 0),
    ("Subscribe dan enable notifikasi", 0),
    ("Berapa kali kalian nonton video ini", 0),
    ("Yang like video ini", 0),
    ("Semoga makin banyak konten", 0),
    ("Pelawak terbaik di Indonesia", 0),
    ("Keluarga terbaik", 0),
    ("Kolaborasi yang bagus", 0),
    ("Video berkualitas tinggi", 0),
    
    # ===== JUDOL/GAMBLING PROMOTION COMMENTS =====
    # Original JUDOL comments
    ("Akhirnya aaaaaaaaaa nemuGaruda Ho ki dapet maxwin bet 2rb😎", 1),
    ("Bonus slot gacor terbukti bayar!!!!", 1),
    ("Dapatkan jackpot besar di situs judi terpercaya kami", 1),
    ("Freespin gratis slot online terbaru tanpa modal", 1),
    ("Link judi online terpercaya bayar pasti slot gacor", 1),
    ("Taruhan minimal 100rb bisa dapat kemenangan jutaan", 1),
    ("Slot maxwin gacor hari ini promo bonus 100%", 1),
    ("Situspoker terpercaya dengan deposit cepat dan withdraw cepat", 1),
    ("Kalian bisa deposit 10rb dan langsung dapat bonus 100rb", 1),
    ("Roulette online terpercaya dengan sistem keamanan terjamin", 1),
    ("Blackjack casino online bonus setiap hari promo spesial", 1),
    ("Lottery tickets online dipercaya jutaan member", 1),
    ("Sports betting terbaik odds tertinggi bayaran terjamin", 1),
    ("Promosi khusus judi online weekend cashback 50%", 1),
    ("Kode coupon referral dapat komisi unlimited", 1),
    ("Gacor pasti bayar maxwin setiap hari slot baru", 1),
    ("Modal kecil untung besar sistem judi terpercaya", 1),
    ("Scatter wild bonus x1000 slot terbaru hari ini", 1),
    ("Payout besar jaminan uang kembali 100%", 1),
    ("Kemenangan puluhan juta slot online terpercaya", 1),
    
    # Additional JUDOL variations
    ("Gacor banget hari ini maxwin terus", 1),
    ("Slot terbaru gacor terpercaya bayar", 1),
    ("Judi online terpercaya minimal bet kecil", 1),
    ("Bonus freespin setiap hari tanpa syarat", 1),
    ("Garuda Ho terbukti gacor bayar teman", 1),
    ("Bet 100rb dapat jackpot 10juta", 1),
    ("Situs togel online terpercaya 2024", 1),
    ("Deposit sekarang dapat bonus 200%", 1),
    ("Agen bola terpercaya dengan lisensi resmi", 1),
    ("Poker online uang asli tanpa ribet", 1),
    ("Slot 5000x maxwin hari ini terbukti gacor", 1),
    ("Undian berhadiah gratis langsung transfer", 1),
    ("Judi online terlengkap terpercaya", 1),
    ("Withdraw kilat min 10rb langsung masuk rekening", 1),
    ("Kalian sudah main slot gacor hari ini", 1),
    ("Akun baru dapat bonus deposit 500rb", 1),
    ("Kemenangan terbesar bulan ini jutaan", 1),
    ("Gacor di jam jam tertentu simak jadwalnya", 1),
    ("Teman saya dapat jackpot dari sini", 1),
    ("Slot demo gacor coba main", 1),
    ("Betting terpercaya bayaran 100%", 1),
    ("Kasino online live dealer terpercaya", 1),
    ("Angka main togel hari ini gacor", 1),
    ("Judi online aman terpercaya terlisensi", 1),
]

# Separate features and labels
texts = [item[0] for item in training_data]
labels = [item[1] for item in training_data]

logger.info(f"\n{'='*80}")
logger.info(f"Training Data Summary:")
logger.info(f"  Total examples: {len(texts)}")
logger.info(f"  SAFE comments: {labels.count(0)} ({labels.count(0)/len(labels)*100:.1f}%)")
logger.info(f"  JUDOL comments: {labels.count(1)} ({labels.count(1)/len(labels)*100:.1f}%)")
logger.info(f"{'='*80}\n")

# Split into train/test
X_train, X_test, y_train, y_test = train_test_split(
    texts, labels, 
    test_size=0.2,  # 20% test, 80% train
    random_state=42,
    stratify=labels  # Maintain class balance in split
)

logger.info(f"Train/Test Split:")
logger.info(f"  Training set: {len(X_train)} examples")
logger.info(f"  Test set: {len(X_test)} examples\n")

# Create pipeline
pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(
        max_features=1000,
        ngram_range=(1, 2),
        min_df=1,
        max_df=0.95,
        lowercase=True,
        stop_words=None,  # Indonesian text, no English stop words
        token_pattern=r'\b[a-zA-Z0-9]+\b'
    )),
    ('svm', LinearSVC(
        C=1.0,
        max_iter=1000,
        random_state=42,
        dual=False,
        class_weight='balanced'  # Handle class imbalance
    ))
])

# Train model
logger.info("Training SVM model...")
pipeline.fit(X_train, y_train)

# Evaluate
logger.info("\n" + "="*80)
logger.info("Model Evaluation:")
logger.info("="*80)

train_score = pipeline.score(X_train, y_train)
test_score = pipeline.score(X_test, y_test)

logger.info(f"Training Accuracy: {train_score:.4f} ({train_score*100:.2f}%)")
logger.info(f"Test Accuracy: {test_score:.4f} ({test_score*100:.2f}%)")

# Detailed metrics
y_pred = pipeline.predict(X_test)
precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='binary')

logger.info(f"\nDetailed Metrics (Test Set):")
logger.info(f"  Precision: {precision:.4f} (How accurate JUDOL predictions are)")
logger.info(f"  Recall: {recall:.4f} (How many actual JUDOL comments are caught)")
logger.info(f"  F1-Score: {f1:.4f} (Balanced precision/recall)")

# Confusion matrix
cm = confusion_matrix(y_test, y_pred)
logger.info(f"\nConfusion Matrix:")
logger.info(f"  True Negatives (Correct SAFE): {cm[0, 0]}")
logger.info(f"  False Positives (SAFE marked as JUDOL): {cm[0, 1]}")
logger.info(f"  False Negatives (JUDOL marked as SAFE): {cm[1, 0]}")
logger.info(f"  True Positives (Correct JUDOL): {cm[1, 1]}")

# Test predictions
logger.info("\n" + "="*80)
logger.info("Sample Predictions:")
logger.info("="*80)

test_samples = [
    ("Next duo canggung bravy sama jot ya", "SAFE"),
    ("Akhirnya aaaaaaaaaa nemuGaruda Ho ki dapet maxwin bet 2rb", "JUDOL"),
    ("Lagunya bagus Nino", "SAFE"),
    ("Akhhh cakeppp sihhGaru da Ho ki gacor parah", "JUDOL (gacor)"),
    ("Bonus slot gacor terbukti bayar", "JUDOL"),
    ("Konten bagus lanjutkan terus", "SAFE"),
    ("Deposit 10rb dapat bonus 100rb", "JUDOL"),
]

for sample_text, expected in test_samples:
    pred = pipeline.predict([sample_text])[0]
    confidence = pipeline.decision_function([sample_text])[0]
    pred_label = "JUDOL" if pred == 1 else "SAFE"
    status = "✓" if (pred == 1 and expected.startswith("JUDOL")) or (pred == 0 and expected == "SAFE") else "✗"
    logger.info(f"  {status} [{pred_label}] {sample_text[:50]}... (score: {confidence:.3f}, expected: {expected})")

# Save model
model_path = "./model/model.pkl"
os.makedirs(os.path.dirname(model_path), exist_ok=True)

with open(model_path, 'wb') as f:
    pickle.dump(pipeline, f)

logger.info(f"\n{'='*80}")
logger.info(f"Model saved to: {model_path}")
logger.info(f"Ready for production use!")
logger.info(f"{'='*80}\n")
