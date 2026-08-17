# 🚀 Quick Start Guide

Panduan cepat untuk setup dan menjalankan JUDOL Comment Guard.

## Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 12+
- Git

## ⚡ 5 Menit Setup

### 1. Clone & Navigate

```bash
cd GEMASTIK
```

### 2. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env - set minimal:
# YOUTUBE_API_KEY=your_api_key
# DATABASE_URL=postgresql://user:password@localhost:5432/judol_db
```

### 3. Setup Database

```bash
# Create database (in psql or terminal)
createdb judol_db

# Tables akan dibuat otomatis saat backend start
```

### 4. Setup Frontend

```bash
cd ../frontend

# Install dependencies
npm install

# Create .env.local (optional, default sudah OK)
cp .env.example .env.local
```

### 5. Run Application

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### 6. Access Application

- Frontend: http://localhost:5173
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## 📋 Getting YouTube API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project
3. Enable YouTube Data API v3
4. Create OAuth 2.0 credentials (API Key)
5. Copy key to `.env` file:
   ```
   YOUTUBE_API_KEY=your_key_here
   ```

## 📁 Project Structure

```
GEMASTIK/
├── backend/          # FastAPI server
│   ├── main.py       # Entry point
│   ├── model/
│   │   └── model.pkl # ML model (copy here)
│   └── ...
├── frontend/         # React app
│   ├── src/
│   └── ...
└── README.md         # Full documentation
```

## 🧪 Test Setup

```bash
# Test backend health
curl http://localhost:8000/health

# Test API
curl http://localhost:8000/docs

# Test frontend
# Open http://localhost:5173 in browser
```

## 🐛 Common Issues

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/macOS
lsof -i :8000
kill -9 <PID>
```

### Database Connection Error
```bash
# Verify PostgreSQL is running
psql -U postgres -c "SELECT 1"

# Check connection string in .env
# Format: postgresql://user:password@host:port/dbname
```

### Model File Not Found
```bash
# Copy model.pkl to backend/model/ folder
# File structure:
# backend/model/model.pkl
```

### YouTube API Error
- Verify API key in .env
- Check API is enabled in Google Cloud Console
- Check API quota limits

## 📖 Next Steps

1. Read [README.md](./README.md) for full documentation
2. Analyze a YouTube video
3. Review moderation interface
4. Check analytics and reports
5. Export data

## 🆘 Need Help?

1. Check [README.md](./README.md) Troubleshooting section
2. Review API docs at http://localhost:8000/docs
3. Check logs in terminal

## 💡 Tips

- Use `--reload` flag for development
- Check browser console for frontend errors
- Monitor backend logs for issues
- Use Swagger UI for API testing
- Save API key securely, don't commit to git

---

**Happy Analyzing! 🎉**
