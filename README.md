# SpendSmart — Smart Expense Tracker

A full-stack personal finance and expense tracking web application built with **React.js**, **Chart.js**, **Python Flask**, **SQLAlchemy**, and **PostgreSQL**.

## Tech Stack
- **Frontend:** React.js (Vite), React Router, Chart.js (`react-chartjs-2`), Lucide Icons, Modern CSS3
- **Backend:** Python Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS, Werkzeug
- **Database:** PostgreSQL (`psycopg` v3 driver)

## Quick Start

### 1. Start PostgreSQL (Optional via Docker)
```bash
docker compose up -d
```
Or point `backend/.env` to any existing PostgreSQL instance:
```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/spendsmart
```

### 2. Run Flask Backend
```bash
cd backend
uv venv .venv
uv pip install -r requirements.txt
.venv/Scripts/python app.py
```
The API runs on `http://127.0.0.1:5000` and automatically initializes tables and seeds a demo account (`alex.morgan@spendsmart.app` / `Demo@1234`).

### 3. Run React Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.
