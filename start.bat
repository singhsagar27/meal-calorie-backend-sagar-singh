@echo off
REM Meal Calorie Count Generator API Startup Script for Windows

echo Starting Meal Calorie Count Generator API...

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check if .env file exists
if not exist ".env" (
    echo Creating .env file from template...
    copy env.example .env
    echo Please update .env file with your actual values before running the application.
    pause
    exit /b 1
)

REM Run database migrations
echo Running database migrations...
alembic upgrade head

REM Start the application
echo Starting FastAPI application...
uvicorn main:app --reload --host 0.0.0.0 --port 8000


