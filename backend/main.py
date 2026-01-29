from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
import routes
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="AI Travel Planner API",
    description="AI-powered travel itinerary generator using LangGraph and Groq",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(routes.router)

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print("✅ Database initialized")
    print(f"🚀 Server running on http://localhost:{os.getenv('BACKEND_PORT', '8001')}")

@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "message": "AI Travel Planner API",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", "8001"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
