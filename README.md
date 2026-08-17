# JUDOL Comment Guard - AI-Based YouTube Comment Moderation System

Sistem moderasi komentar YouTube berbasis machine learning untuk mendeteksi dan menyensor promosi judi online (JUDOL).

**JUDOL** = **JU**di **O**nline → **L**arangan

## 📋 Daftar Isi

- [Ikhtisar](#ikhtisar)
- [Fitur Utama](#fitur-utama)
- [Arsitektur Sistem](#arsitektur-sistem)
- [Setup Awal](#setup-awal)
- [Instalasi Backend](#instalasi-backend)
- [Instalasi Frontend](#instalasi-frontend)
- [Konfigurasi Database](#konfigurasi-database)
- [Menjalankan Aplikasi](#menjalankan-aplikasi)
- [API Endpoints](#api-endpoints)
- [Struktur Database](#struktur-database)
- [Model Machine Learning](#model-machine-learning)
- [Penggunaan](#penggunaan)
- [Troubleshooting](#troubleshooting)
- [Deployment](#deployment)

## 🎯 Ikhtisar

JUDOL Comment Guard adalah platform moderasi komentar YouTube yang mengintegrasikan machine learning untuk mendeteksi promosi judi online. Sistem ini mengambil data publik dari YouTube Data API, memproses komentar menggunakan model ML (TF-IDF + LinearSVC), dan menyajikan dashboard interaktif untuk moderasi.

### Alur Sistem

```
YouTube Video URL
      ↓
Ekstraksi Video ID
      ↓
YouTube Data API → Ambil Data Video & Komentar
      ↓
Backend Processing
      ↓
Text Preprocessing → TF-IDF Vectorization
      ↓
model.pkl (LinearSVC) → Klasifikasi Komentar
      ↓
Database Penyimpanan
      ↓
Frontend Dashboard → Visualisasi & Moderasi
      ↓
Export Report
```

## ✨ Fitur Utama

### 1. **Analisis Video YouTube**
- Masukkan URL video atau Video ID YouTube
- Otomatis ambil informasi video dan semua komentar
- Dukungan URL formats: full URL, short URL, direct ID
- Pagination untuk dataset besar

### 2. **Klasifikasi Komentar**
- Binary classification: `SAFE` vs `SUSPECTED_PROMOTION`
- Risk scoring (0-1) untuk setiap komentar
- Decision scores dari model untuk interpretability

### 3. **Interface Moderasi**
- Tampilkan komentar terdeteksi dengan masking
- Tombol "Show Original" untuk admin/moderator
- Filter by status, search, dan sort
- Sistem pagination

### 4. **Dashboard Analytics**
- Statistik keseluruhan (total, safe, suspected)
- Detection rate dan risk scores
- Visualisasi charts (pie, bar)
- Summary per video

### 5. **Model Information**
- Detail arsitektur model (TF-IDF + LinearSVC)
- Evaluation metrics (accuracy, precision, recall, F1)
- Classification classes dan specifications
- Technical implementation details

### 6. **Database Penyimpanan**
- PostgreSQL untuk data persistence
- Tables: videos, comments, moderator_actions, video_analytics
- Support untuk tracking moderator actions

## 🏗️ Arsitektur Sistem

### Stack Teknologi

#### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL
- **ML Framework**: scikit-learn
- **API Integration**: YouTube Data API v3
- **Async**: aiohttp, asyncio

#### Frontend
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Icons**: Lucide React
- **HTTP Client**: Axios

### Project Structure

```
GEMASTIK/
├── backend/
│   ├── main.py                 # FastAPI app entry point
│   ├── requirements.txt         # Python dependencies
│   ├── .env.example             # Environment template
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py            # Configuration settings
│   │   ├── models/
│   │   │   ├── database.py      # SQLAlchemy setup
│   │   │   └── models.py        # DB models
│   │   ├── schemas/
│   │   │   └── comment.py       # Pydantic schemas
│   │   ├── services/
│   │   │   ├── youtube_service.py  # YouTube API
│   │   │   ├── prediction_service.py  # ML model
│   │   │   └── preprocessing.py     # Text preprocessing
│   │   └── routers/
│   │       ├── videos.py        # Video endpoints
│   │       ├── predictions.py    # Prediction endpoints
│   │       └── analytics.py      # Analytics endpoints
│   └── model/
│       └── model.pkl            # ML model file
│
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── index.html
│   ├── .env.example
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── index.css
│       ├── api/
│       │   └── client.ts        # API client
│       ├── components/
│       │   ├── Layout/          # Sidebar, Header
│       │   ├── Cards/           # StatCard, VideoCard
│       │   ├── Comments/        # CommentCard
│       │   └── Common/          # LoadingSpinner, etc
│       ├── pages/
│       │   ├── Dashboard.tsx
│       │   ├── AnalyzeVideo.tsx
│       │   ├── ModerationPanel.tsx
│       │   ├── Analytics.tsx
│       │   └── ModelInfo.tsx
│       ├── hooks/
│       │   └── useApi.ts        # Custom hooks
│       ├── types/
│       │   └── index.ts         # TypeScript types
│       └── utils/
│           └── helpers.ts       # Utility functions
│
├── README.md
└── .gitignore
```

## 🚀 Setup Awal

### Prerequisites

- **Python 3.9+**
- **Node.js 18+ dan npm/yarn**
- **PostgreSQL 12+**
- **Git**

### System Requirements

- RAM: Minimum 4GB (untuk inference model)
- Storage: Minimum 2GB untuk database
- Internet: Untuk YouTube API access

## 💻 Instalasi Backend

### 1. Clone Repository

```bash
cd GEMASTIK
```

### 2. Setup Python Virtual Environment

```bash
cd backend

# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Environment Variables

```bash
# Copy template
cp .env.example .env

# Edit .env dengan editor pilihan Anda
# Minimal setup diperlukan:
# - YOUTUBE_API_KEY
# - DATABASE_URL
```

#### Environment Variables yang Diperlukan

```env
# YouTube API
YOUTUBE_API_KEY=your_youtube_api_key_here

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/judol_db

# Environment
ENVIRONMENT=development

# URLs
BACKEND_URL=http://localhost:8000
FRONTEND_URL=http://localhost:5173

# Model
MODEL_PATH=./model/model.pkl
```

### 5. Setup Database

```bash
# Pastikan PostgreSQL sudah berjalan

# Create database
createdb judol_db

# Tables akan dibuat otomatis oleh SQLAlchemy saat aplikasi start
```

### 6. Copy Model File

```bash
# Copy model.pkl ke folder model/
# Struktur folder:
# backend/
#   └── model/
#       └── model.pkl
```

### 7. Test Backend

```bash
# Start server
uvicorn main:app --reload

# Test health endpoint
curl http://localhost:8000/health

# Access API docs
# Swagger UI: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc
```

## 🎨 Instalasi Frontend

### 1. Navigate to Frontend Directory

```bash
cd ../frontend
```

### 2. Install Dependencies

```bash
npm install
# atau
yarn install
```

### 3. Konfigurasi Environment

```bash
# Copy template
cp .env.example .env.local

# Edit .env.local jika backend bukan di localhost:8000
VITE_API_URL=http://localhost:8000/api/v1
```

### 4. Start Development Server

```bash
npm run dev
# atau
yarn dev

# Aplikasi akan berjalan di http://localhost:5173
```

### 5. Build untuk Production

```bash
npm run build
# atau
yarn build

# Hasil build ada di folder dist/
```

## 🗄️ Konfigurasi Database

### PostgreSQL Setup

```bash
# Windows (jika PostgreSQL di PATH)
psql -U postgres

# Create database
CREATE DATABASE judol_db;
CREATE USER judol_user WITH PASSWORD 'your_password';
ALTER ROLE judol_user SET client_encoding TO 'utf8';
ALTER ROLE judol_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE judol_user SET default_transaction_deferrable TO on;
ALTER ROLE judol_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE judol_db TO judol_user;
\q
```

### Database URL Format

```
postgresql://username:password@localhost:5432/judol_db
```

### Mengakses Database

```bash
# Connect ke database
psql -U judol_user -d judol_db -h localhost

# Lihat tables
\dt

# Lihat schema specific table
\d videos

# Keluar
\q
```

## 🏃 Menjalankan Aplikasi

### Terminal 1: Backend

```bash
cd backend

# Activate venv
source venv/bin/activate  # Linux/macOS
# atau
venv\Scripts\activate     # Windows

# Start server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Output:
# Uvicorn running on http://0.0.0.0:8000
# Press CTRL+C to quit
```

### Terminal 2: Frontend

```bash
cd frontend

# Start dev server
npm run dev

# Output:
# VITE v5.0.0 running at:
# > Local: http://localhost:5173/
```

### Akses Aplikasi

- **Frontend**: http://localhost:5173
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📡 API Endpoints

### Base URL
```
http://localhost:8000/api/v1
```

### Videos Endpoints

#### Analyze Video
```http
POST /videos/analyze
Content-Type: application/json

{
  "url": "https://www.youtube.com/watch?v=...",
  "max_comments": 100
}

Response: {
  "video_id": "...",
  "title": "...",
  "channel": "...",
  "total_comments_analyzed": 100,
  "safe_comments": 87,
  "suspected_comments": 13,
  "blocked_comments": 13,
  "detection_rate": 13.0,
  "average_risk_score": 0.45,
  "analyzed_at": "2024-01-01T10:00:00"
}
```

#### Get Video Info
```http
GET /videos/{video_id}

Response: {
  "id": 1,
  "video_id": "...",
  "title": "...",
  "channel": "...",
  "thumbnail": "...",
  "url": "...",
  "total_comments": 100,
  "analyzed_at": "2024-01-01T10:00:00",
  "created_at": "2024-01-01T10:00:00",
  "updated_at": "2024-01-01T10:00:00"
}
```

#### List Videos
```http
GET /videos?skip=0&limit=10

Response: [
  { video object },
  ...
]
```

### Comments Endpoints

#### Get Comments
```http
GET /videos/{video_id}/comments?status=ALL&search=&sort=recent&skip=0&limit=20

Query Parameters:
- status: ALL | SAFE | SUSPECTED | BLOCKED
- search: Search term
- sort: recent | liked | risk
- skip: Pagination offset
- limit: Items per page

Response: [
  {
    "id": 1,
    "comment_id": "...",
    "video_id": 1,
    "author": "...",
    "text": "...",
    "published_at": "2024-01-01T10:00:00",
    "like_count": 5,
    "reply_count": 0,
    "prediction": "SAFE",
    "moderation_status": "SAFE",
    "confidence_score": -2.5,
    "risk_score": 0.1,
    ...
  }
]
```

#### Get Comment Detail
```http
GET /videos/{video_id}/comments/{comment_id}?show_original=false

Query Parameters:
- show_original: false (untuk moderator/admin set true)

Response: Comment object atau MaskedComment object
```

#### Moderate Comment
```http
POST /videos/{video_id}/comments/{comment_id}/moderate
Content-Type: application/json

{
  "new_status": "SAFE",
  "reason": "False positive"
}

Response: {
  "message": "Comment status updated",
  "previous_status": "SUSPECTED_PROMOTION",
  "new_status": "SAFE"
}
```

### Predictions Endpoint

#### Predict Comment
```http
POST /predictions/predict
Content-Type: application/json

{
  "text": "Bonus deposit 100% klik link di bio"
}

Response: {
  "text": "Bonus deposit 100% klik link di bio",
  "prediction": "SUSPECTED_PROMOTION",
  "confidence_score": 2.5,
  "risk_score": 0.92,
  "is_promotion": true
}
```

### Analytics Endpoints

#### Get Video Analytics
```http
GET /videos/{video_id}/analytics

Response: {
  "video_id": "...",
  "total_comments": 100,
  "safe_comments": 87,
  "suspected_comments": 13,
  "blocked_comments": 13,
  "detection_rate": 13.0,
  "average_risk_score": 0.45,
  "most_recent_update": "2024-01-01T10:00:00"
}
```

#### Get Summary Analytics
```http
GET /analytics/summary

Response: {
  "total_videos_analyzed": 5,
  "total_comments_analyzed": 500,
  "safe_comments": 435,
  "suspected_comments": 65,
  "detection_rate": 13.0,
  "average_risk_score": 0.45
}
```

#### Get Model Info
```http
GET /model-info

Response: {
  "model_name": "TF-IDF + LinearSVC",
  "input_type": "YouTube Comment Text",
  "output_type": "Comment Classification",
  "classes": ["SAFE", "SUSPECTED_PROMOTION"],
  "accuracy": 0.92,
  "precision": 0.88,
  "recall": 0.85,
  "f1_score": 0.86,
  "description": "...",
  "version": "1.0.0"
}
```

## 🗃️ Struktur Database

### Videos Table
```sql
CREATE TABLE videos (
  id SERIAL PRIMARY KEY,
  video_id VARCHAR(255) UNIQUE NOT NULL,
  title VARCHAR(500) NOT NULL,
  channel VARCHAR(255) NOT NULL,
  channel_id VARCHAR(255),
  thumbnail VARCHAR(500),
  url VARCHAR(500) NOT NULL,
  total_comments INTEGER DEFAULT 0,
  analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Comments Table
```sql
CREATE TABLE comments (
  id SERIAL PRIMARY KEY,
  comment_id VARCHAR(255) UNIQUE NOT NULL,
  video_id INTEGER NOT NULL REFERENCES videos(id),
  author VARCHAR(255) NOT NULL,
  author_id VARCHAR(255),
  text TEXT NOT NULL,
  original_text TEXT,
  published_at TIMESTAMP NOT NULL,
  like_count INTEGER DEFAULT 0,
  reply_count INTEGER DEFAULT 0,
  prediction VARCHAR(50) DEFAULT 'SAFE',
  moderation_status VARCHAR(50) DEFAULT 'SAFE',
  confidence_score FLOAT,
  risk_score FLOAT,
  is_flagged VARCHAR(50),
  flag_reason TEXT,
  analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### ModeratorActions Table
```sql
CREATE TABLE moderator_actions (
  id SERIAL PRIMARY KEY,
  comment_id INTEGER NOT NULL REFERENCES comments(id),
  previous_status VARCHAR(50),
  new_status VARCHAR(50) NOT NULL,
  reason TEXT,
  moderator_id VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### VideoAnalytics Table
```sql
CREATE TABLE video_analytics (
  id SERIAL PRIMARY KEY,
  video_id INTEGER NOT NULL REFERENCES videos(id),
  total_comments INTEGER DEFAULT 0,
  safe_comments INTEGER DEFAULT 0,
  suspected_comments INTEGER DEFAULT 0,
  blocked_comments INTEGER DEFAULT 0,
  detection_rate FLOAT DEFAULT 0.0,
  average_risk_score FLOAT DEFAULT 0.0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🤖 Model Machine Learning

### Model Specification

- **Model Type**: Supervised Binary Classification
- **Algorithm**: Linear Support Vector Machine (LinearSVC)
- **Feature Extraction**: TF-IDF Vectorization
- **Input**: YouTube comment text (preprocessed)
- **Output**: Binary classification (SAFE / SUSPECTED_PROMOTION)
- **Decision Scores**: Raw scores from LinearSVC (untuk risk assessment)

### How It Works

1. **Input Preprocessing**:
   - Text normalization (lowercase, whitespace cleaning)
   - Tokenization
   - Stop word handling (if applicable)

2. **Feature Extraction**:
   - TF-IDF Vectorization
   - Mengubah teks menjadi numerical features

3. **Classification**:
   - LinearSVC classification
   - Decision function untuk raw scores

4. **Post-processing**:
   - Normalize scores to 0-1 range (sigmoid)
   - Assign moderation status

### Model Loading

Model dimuat dari pickle file pada backend startup:

```python
# backend/app/services/prediction_service.py
with open(settings.MODEL_PATH, 'rb') as f:
    model = pickle.load(f)
```

### Making Predictions

```python
# Single prediction
prediction, confidence_score = PredictionService.predict("Bonus deposit 100%...")

# Returns:
# prediction: "SUSPECTED_PROMOTION" atau "SAFE"
# confidence_score: Raw LinearSVC decision score (dapat negative)
```

### Model Evaluation Metrics

Jika metrics tersedia dari training:

- **Accuracy**: Overall correctness
- **Precision**: True positives / (True positives + False positives)
- **Recall**: True positives / (True positives + False negatives)
- **F1-Score**: Harmonic mean dari precision dan recall

**Note**: Metrics akan ditampilkan jika tersedia di model info file.

## 📖 Penggunaan

### 1. Analyze Video

1. Klik "Analyze Video" di sidebar
2. Paste YouTube URL atau Video ID
3. Set maximum comments (default: 100)
4. Klik "Analyze Video"
5. Tunggu proses selesai
6. Lihat hasil analisis

### 2. Review Comments

1. Klik "Moderation" di sidebar
2. Pilih filter status (All, Safe, Suspected, Blocked)
3. Search komentar
4. Sort by recent, liked, atau risk
5. Klik comment untuk detail
6. Gunakan "Show Original" jika admin
7. Moderate comment status

### 3. View Analytics

1. Klik "Analytics" di sidebar
2. Lihat summary statistics
3. View charts dan visualizations
4. Export reports jika diperlukan

### 4. Model Information

1. Klik "Model Information" di sidebar
2. Lihat model architecture
3. Check evaluation metrics
4. Baca technical implementation details

## 🔧 Troubleshooting

### Backend Issues

#### Model File Not Found
```
Error: Model file not found at ./model/model.pkl
```

**Solution**:
1. Pastikan `model.pkl` ada di `backend/model/` folder
2. Check `MODEL_PATH` di `.env` file
3. Pastikan path adalah relative atau absolute path yang benar

#### YouTube API Error
```
Error: YOUTUBE_API_KEY is not configured
```

**Solution**:
1. Dapatkan API key dari Google Cloud Console
2. Enable YouTube Data API v3
3. Set `YOUTUBE_API_KEY` di `.env`
4. Restart backend

#### Database Connection Error
```
Error: could not connect to server: Connection refused
```

**Solution**:
1. Pastikan PostgreSQL sudah running
2. Check `DATABASE_URL` di `.env`
3. Verify database credentials
4. Create database jika belum ada: `createdb judol_db`

#### Port Already in Use
```
ERROR: Address already in use
```

**Solution**:
```bash
# Linux/macOS
lsof -i :8000
kill -9 <PID>

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Frontend Issues

#### API Connection Error
```
Failed to fetch from http://localhost:8000
```

**Solution**:
1. Pastikan backend sudah running
2. Check `VITE_API_URL` di `.env.local`
3. Verify CORS settings di backend

#### Node Modules Issue
```
Module not found
```

**Solution**:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Common Issues

#### Comments Not Loading
1. Check YouTube API quota
2. Verify video ID is valid
3. Check if comments are enabled on video
4. Check backend logs for errors

#### Model Prediction Fails
1. Verify model.pkl is compatible with scikit-learn version
2. Check text input is not empty
3. Verify preprocessing matches training

## 🚢 Deployment

### Prerequisites
- Server dengan Python 3.9+
- PostgreSQL database
- Nginx/Apache untuk reverse proxy
- SSL certificate untuk HTTPS

### Backend Deployment (Production)

```bash
# 1. Setup virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup .env dengan production settings
cp .env.example .env
# Edit .env dengan production values

# 4. Setup database
createdb judol_db_prod

# 5. Run with Gunicorn
pip install gunicorn
gunicorn main:app -w 4 -b 0.0.0.0:8000

# Atau setup systemd service
sudo cp judol-backend.service /etc/systemd/system/
sudo systemctl enable judol-backend
sudo systemctl start judol-backend
```

### Frontend Deployment (Production)

```bash
# 1. Build
cd frontend
npm run build

# 2. Serve with Nginx
# Copy dist folder ke nginx root
sudo cp -r dist/* /var/www/judol/

# 3. Configure Nginx
# Setup proxy ke backend API
# Setup SSL certificates
# Enable gzip compression
```

### Environment Checklist

- [ ] API keys disimpan di environment variables
- [ ] Database password aman
- [ ] HTTPS enabled
- [ ] CORS properly configured
- [ ] Rate limiting enabled
- [ ] Logging setup
- [ ] Database backups configured
- [ ] Model file permissions correct
- [ ] Environment variables di production tidak hardcoded

### Docker Deployment (Optional)

Dapat membuat Dockerfile untuk containerization:

```dockerfile
# Backend Dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0"]
```

## 📝 Catatan Penting

1. **Privacy & Security**:
   - Jangan expose API key ke frontend
   - Model file hanya di backend
   - Sanitize user inputs
   - Implementasi authentication jika diperlukan

2. **Performance**:
   - Batch comments processing untuk dataset besar
   - Implementasi caching jika diperlukan
   - Optimize database queries
   - Monitor API quota YouTube

3. **Maintenance**:
   - Regular database backups
   - Monitor error logs
   - Update dependencies berkala
   - Retrain model dengan data baru

4. **Research**:
   - Dokumentasikan methodology
   - Track model performance metrics
   - Collect feedback dari moderators
   - Publish results jika applicable

## 📄 Lisensi

Project ini adalah untuk keperluan research dan educational purposes.

## 👥 Support

Untuk issues, feature requests, atau questions:
1. Check existing documentation
2. Review troubleshooting section
3. Contact development team

---

**Version**: 1.0.0  
**Last Updated**: January 2024  
**Maintenance Status**: Active
