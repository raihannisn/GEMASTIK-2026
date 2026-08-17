"""
Script untuk melatih SVM model untuk deteksi JUDOL (Online Gambling Promotion)
"""

import pickle
import logging
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.preprocessing import StandardScaler
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Training data: Indonesian comments labeled as SAFE (0) or SUSPECTED_PROMOTION (1)
training_data = [
    # SAFE comments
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
    
    # JUDOL/Gambling Promotion comments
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
]

# Separate features and labels
texts = [item[0] for item in training_data]
labels = [item[1] for item in training_data]

logger.info(f"Training data: {len(texts)} comments")
logger.info(f"Safe comments: {labels.count(0)}")
logger.info(f"Gambling promotion comments: {labels.count(1)}")

# Create pipeline: TF-IDF + SVM
pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(
        max_features=1000,
        ngram_range=(1, 2),
        min_df=1,
        max_df=0.95,
        lowercase=True,
        stop_words=None,  # Don't use English stop words for Indonesian text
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

# Train the model
logger.info("Training SVM model...")
pipeline.fit(texts, labels)

# Evaluate on training data
train_score = pipeline.score(texts, labels)
logger.info(f"Training accuracy: {train_score:.4f}")

# Test predictions on some examples
test_samples = [
    "Next duo canggung bravy sama jot ya😅",  # Should be SAFE
    "Akhirnya aaaaaaaaaa nemuGaruda Ho ki dapet maxwin bet 2rb😎",  # Should be JUDOL
    "Bonus slot gacor terbukti bayar",  # Should be JUDOL
    "Lagunya bagus Nino",  # Should be SAFE
]

logger.info("\nTest predictions:")
for sample in test_samples:
    pred = pipeline.predict([sample])[0]
    confidence = pipeline.decision_function([sample])[0]
    label = "JUDOL" if pred == 1 else "SAFE"
    logger.info(f"  [{label}] {sample[:50]}... (score: {confidence:.4f})")

# Save model
model_path = "./model/model.pkl"
os.makedirs(os.path.dirname(model_path), exist_ok=True)

with open(model_path, 'wb') as f:
    pickle.dump(pipeline, f)

logger.info(f"\n✓ Model saved to {model_path}")
logger.info("Model is ready for use in the application!")
