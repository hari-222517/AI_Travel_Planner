@echo off
echo ========================================
echo AI Travel Planner - Backend Setup
echo ========================================
echo.

cd backend

echo Creating virtual environment...
python -m venv venv

echo.
echo Activating virtual environment...
call venv\Scripts\activate

echo.
echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Copy .env.example to .env
echo 2. Edit .env and add your GROQ_API_KEY and DATABASE_URL
echo 3. Create PostgreSQL database: createdb travel_planner
echo 4. Run: python main.py
echo.
pause
