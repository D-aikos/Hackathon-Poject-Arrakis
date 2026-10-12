# Setup Guide

> **This file is read by the automated evaluation pipeline. Be precise and complete.**

## Prerequisites

Before you begin, ensure you have the following installed:

- [x] Python 3.11+
- [x] Node.js 18+ and npm
- [x] Google Gemini API Key (obtain from [Google AI Studio](https://aistudio.google.com/))

## Environment Variables

Copy `.env.example` to `.env` and fill in your Gemini API key:

```bash
cp .env.example .env
```

| Variable | Description | Required | Default |
|---|---|---|---|
| `GEMINI_API_KEY` | Your Google Gemini API Key | Yes (for live mode) | `""` |
| `GEMINI_MODEL` | Gemini LLM model identifier | No | `gemini-3.8-flash` |
| `GEMINI_MODE` | Execution mode (`live` or `mock`) | No | `live` |
| `DEMO_MODE` | Enable synthetic Jamtara demo dataset | No | `True` |

*(Note: Set `GEMINI_MODE=mock` to run offline without an external API key).*

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/D-aikos/bob-ai-hackathon-The-Exploiters.git
cd bob-ai-hackathon-The-Exploiters

# 2. Install backend dependencies
pip install -r src/backend/requirements.txt

# 3. Install frontend dependencies
cd src/frontend
npm install
cd ../..
```

## Running the Application

To run the application, open **two separate terminals**:

### Terminal 1: Start the Backend (FastAPI / Uvicorn)
```bash
python -m uvicorn src.backend.app.main:app --reload --port 8000
```
- Available at: `http://127.0.0.1:8000`
- Swagger OpenAPI documentation: `http://127.0.0.1:8000/docs`

### Terminal 2: Start the Frontend (React / Vite)
```bash
cd src/frontend
npm run dev
```
- Available at: `http://localhost:5173`

## Running Tests & Verifications

```bash
# Test Gemini connection
python src/backend/test_gemini_connection.py

# Verify demo data generation
python src/scripts/generate_demo_data.py

# Check submission requirements
python src/scripts/check_submission.py
```

## Quick Demo

1. Open `http://localhost:5173` in your browser.
2. Click **Start Jamtara Syndicate Demo Case** to automatically load 458 forensic entities and 365 cross-source links.
3. Observe real-time progress steps as Google Gemini conducts cross-source threat analysis and generates the case brief.

## Troubleshooting

| Issue | Solution |
|---|---|
| `ModuleNotFoundError: No module named 'src'` | Run from the repository root, or ensure `python -m uvicorn ...` is used. |
| `GEMINI_API_KEY is missing` | Ensure your `.env` contains `GEMINI_API_KEY="AIza..."` or set `GEMINI_MODE=mock`. |
| Port 8000 already in use | Stop any process already bound to 8000, or choose a different port. |
