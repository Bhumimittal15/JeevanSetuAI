# JEEVANSETU AI — Software Prototype
Software-only disaster rescue coordination prototype.

## Stack
Frontend: React + Vite + Leaflet
Backend: FastAPI + SQLAlchemy + SQLite by default
Real-time: WebSocket
AI: detection REST APIs + simulation
Database: SQLite default; PostgreSQL schema included

## Run backend
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

## Run frontend
cd frontend
npm install
npm run dev

Open the Vite URL. Click Create Demo Disaster, then Simulate Survivor.
