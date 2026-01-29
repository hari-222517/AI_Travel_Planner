# AI-Powered Travel Planner

An intelligent travel planning application that uses AI to generate personalized trip itineraries based on user preferences, budget, and interests.

## 🌟 Features

- **AI-Powered Itinerary Generation**: Uses LangGraph and Groq to create detailed, day-wise travel plans
- **Smart Budget Optimization**: Automatically balances activities and accommodation within your budget
- **Personalized Recommendations**: Tailored suggestions based on your interests (Adventure, Culture, Food, Nature, etc.)
- **Hotel Recommendations**: AI-curated accommodation options with ratings and amenities
- **PDF Export**: Download your complete itinerary as a professionally formatted PDF
- **Modern UI**: Beautiful, responsive interface with dark theme and smooth animations
- **CRUD Operations**: Save, edit, and manage multiple trip plans

## 🛠️ Tech Stack

### Frontend
- **React 18** with TypeScript
- **Vite** for fast development and building
- **React Router** for navigation
- **Zustand** for state management
- **React Hook Form** for form handling
- **Axios** for API communication
- **Lucide React** for icons

### Backend
- **FastAPI** - Modern Python web framework
- **LangGraph** - AI workflow orchestration
- **Groq** - High-performance LLM inference
- **SQLAlchemy** - ORM for database operations
- **PostgreSQL** - Relational database
- **ReportLab** - PDF generation

## 📋 Prerequisites

- **Node.js** (v18 or higher)
- **Python** (v3.10 or higher)
- **PostgreSQL** (v14 or higher)
- **Groq API Key** ([Get one here](https://console.groq.com))

## 🚀 Setup Instructions

### 1. Clone the Repository

```bash
cd "P:\smart travel planner"
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Edit .env and add your configuration:
# - DATABASE_URL: Your PostgreSQL connection string
# - GROQ_API_KEY: Your Groq API key
```

### 3. Database Setup

```bash
# Create PostgreSQL database
createdb travel_planner

# Or using psql:
psql -U postgres
CREATE DATABASE travel_planner;
\q

# The tables will be created automatically when you start the server
```

### 4. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# The frontend will proxy API requests to http://localhost:8000
```

## 🎯 Running the Application

### Start Backend Server

```bash
cd backend
venv\Scripts\activate  # Activate virtual environment
python main.py

# Server will start at http://localhost:8000
# API docs available at http://localhost:8000/docs
```

### Start Frontend Development Server

```bash
cd frontend
npm run dev

# Application will open at http://localhost:5173
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/generate-itinerary` | Generate new trip itinerary |
| GET | `/api/itineraries` | Get all saved trips |
| GET | `/api/itineraries/{id}` | Get specific trip |
| PUT | `/api/itineraries/{id}` | Update trip itinerary |
| DELETE | `/api/itineraries/{id}` | Delete trip |
| GET | `/api/export-pdf/{id}` | Export trip as PDF |

## 🎨 Usage Guide

1. **Create a Trip**:
   - Enter your destination
   - Select number of days (1-30)
   - Set your budget using the slider
   - Choose your interests (Adventure, Culture, Food, etc.)
   - Click "Generate Itinerary"

2. **View Itinerary**:
   - Browse day-by-day plans
   - Expand/collapse daily activities
   - View hotel recommendations
   - Check budget breakdown

3. **Export to PDF**:
   - Click "Export PDF" button
   - Download professionally formatted itinerary
   - Share or print your travel plans

## 🔧 Environment Variables

### Backend (.env)

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/travel_planner
GROQ_API_KEY=your_groq_api_key_here
BACKEND_PORT=8000
FRONTEND_URL=http://localhost:5173
```

### Frontend (Optional)

Create `frontend/.env` if you need to customize:

```env
VITE_API_URL=http://localhost:8000
```

## 🏗️ Project Structure

```
smart travel planner/
├── backend/
│   ├── main.py              # FastAPI application entry point
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── routes.py            # API endpoints
│   ├── ai_engine.py         # LangGraph workflow
│   ├── pdf_generator.py     # PDF export functionality
│   ├── requirements.txt     # Python dependencies
│   └── .env.example         # Environment variables template
│
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── services/        # API service layer
│   │   ├── store/           # Zustand state management
│   │   ├── types.ts         # TypeScript interfaces
│   │   ├── App.tsx          # Main app component
│   │   ├── main.tsx         # React entry point
│   │   └── index.css        # Global styles
│   ├── package.json         # Node dependencies
│   ├── vite.config.ts       # Vite configuration
│   └── tsconfig.json        # TypeScript configuration
│
└── README.md                # This file
```

## 🤖 AI Workflow

The application uses LangGraph to orchestrate the AI workflow:

1. **Research Destination**: Gathers information about the destination
2. **Generate Daily Itinerary**: Creates day-wise plans with activities
3. **Recommend Hotels**: Suggests accommodations based on budget
4. **Optimize Budget**: Ensures total cost stays within budget

## 🎨 Design Features

- **Dark Theme**: Modern dark mode with vibrant gradient accents
- **Glassmorphism**: Frosted glass effects for cards and modals
- **Smooth Animations**: Micro-interactions and transitions
- **Responsive Design**: Works seamlessly on desktop and mobile
- **Premium Aesthetics**: Curated color palette and typography

## 🐛 Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL is running
- Verify DATABASE_URL in .env
- Check database exists: `psql -l`

### Groq API Errors
- Verify GROQ_API_KEY is correct
- Check API quota/limits
- Ensure internet connection

### Frontend Build Issues
- Clear node_modules: `rm -rf node_modules && npm install`
- Clear Vite cache: `rm -rf node_modules/.vite`

## 📝 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **LangGraph** for AI workflow orchestration
- **Groq** for fast LLM inference
- **FastAPI** for the excellent Python framework
- **React** and **Vite** for modern frontend development

---

**Happy Traveling! ✈️🌍**
