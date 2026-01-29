# 🚀 Quick Start Guide - AI Travel Planner

## Prerequisites
- ✅ Node.js v18+ installed
- ✅ Python 3.10+ installed  
- ✅ PostgreSQL running
- ✅ Groq API key ([Get one free](https://console.groq.com))

## 5-Minute Setup

### Step 1: Backend Setup (2 minutes)

```bash
# Navigate to project
cd "P:\smart travel planner"

# Run backend setup
setup-backend.bat

# Create .env file
cd backend
copy .env.example .env
```

**Edit `backend\.env`** and add:
```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/travel_planner
GROQ_API_KEY=your_groq_api_key_here
```

### Step 2: Database Setup (1 minute)

```bash
# Create database
createdb travel_planner
```

### Step 3: Frontend Setup (2 minutes)

```bash
# Run frontend setup
setup-frontend.bat
```

## Running the App

### Terminal 1: Start Backend
```bash
cd backend
venv\Scripts\activate
python main.py
```
✅ Backend running at http://localhost:8000

### Terminal 2: Start Frontend
```bash
cd frontend
npm run dev
```
✅ Frontend running at http://localhost:5173

## First Trip

1. Open http://localhost:5173
2. Enter destination: **"Paris"**
3. Days: **5**
4. Budget: **$2000**
5. Select interests: **Culture, Food**
6. Click **"Generate Itinerary"**
7. Wait 10-15 seconds for AI to create your plan
8. Explore your personalized itinerary!
9. Export as PDF to save/share

## Troubleshooting

**Database connection error?**
- Check PostgreSQL is running: `pg_ctl status`
- Verify DATABASE_URL in .env

**Groq API error?**
- Verify GROQ_API_KEY in .env
- Check API quota at console.groq.com

**Frontend can't connect?**
- Ensure backend is running on port 8000
- Check CORS settings in backend/main.py

## API Documentation

Interactive API docs: http://localhost:8000/docs

## Support

See [README.md](file:///P:/smart%20travel%20planner/README.md) for detailed documentation.

---

**Happy Planning! ✈️🌍**
