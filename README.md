# 🚀 Cyber Fraud Network Analyzer

An automated, AI-powered forensic threat intelligence platform that ingests fragmented cybercrime records (SIM registrations, bank transactions, device fingerprints, call detail records) to construct interactive knowledge graphs and detect coordinated fraud rings using **Google Gemini**.

---

## 👥 Team

| Field | Value |
|---|---|
| **Team Name** | ATREIDES |
| **Track** | AI |
| **Team Lead** | Dhaval — dhaval.btmtcs1242911@nfsu.ac.in |
| **Members** | Abhinav, Dheemanath, Tanmay, Dhaval |

---

## 🎯 Problem Statement

Tracing decentralized cybercriminal syndicates is a major challenge for cybersecurity analysts, financial institutions, and law enforcement agencies. Fraud operations deliberately disperse activities across burner SIMs, proxy digital wallets, and multiple hardware devices, leaving behind disconnected logs. Manual cross-referencing of these massive data volumes is slow and error-prone, allowing coordinated fraud syndicates to launder illicit funds and dismantle infrastructure before investigators can intervene.

## 💡 Solution

The **Cyber Fraud Network Analyzer** automates end-to-end cybercrime investigation by:
1. **Ingesting & Normalizing** multi-source cybersecurity logs (telecom, banking, device, CDRs).
2. **Synthesizing an Entity Knowledge Graph** via Cytoscape.js that reveals concealed bridges and shared infrastructure between suspicious entities.
3. **Reasoning with Google Gemini (Gemini 3.8 Flash)** to uncover hidden fraud ring coordinators, identify money mule fan-outs, and produce explainable connection rationales.
4. **Generating Statutory Case Briefs & FIR Documents** with chronological timelines, cited evidentiary logs, and immediate enforcement recommendations.

---

## ✨ Key Features

- **Automated Multi-Source Ingestion:** Normalizes fragmented CSV evidence (SIM registries, bank ledgers, device fingerprints, CDRs) into structured forensic entities.
- **Interactive Forensic Knowledge Graph:** Canvas-rendered cross-source entity relationship graph with Cytoscape.js featuring dark mode forensic aesthetics.
- **Google Gemini Threat Reasoning:** AI-driven coordinator detection, mule account cluster identification, and confidence scoring.
- **Explainable Relationship Inferences:** Click any graph edge to inspect evidence citations, confidence scores, and forensic rationales.
- **Automated Case Brief & Statutory FIR Export:** Instant investigative brief generation with copy/export capability ready for enforcement action.
- **Preloaded Jamtara Syndicate Demo Case:** Instant single-click demo loading 458 forensic entities and 365 cross-source links.

---

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| **Languages** | Python 3.11+, TypeScript |
| **Backend Framework** | FastAPI, Uvicorn, Pydantic v2, Pandas, HTTPX |
| **Frontend Framework** | React 19, Vite, TailwindCSS, Lucide Icons |
| **AI / Reasoning Engine** | Google Gemini (Gemini 3.8 Flash via `google-genai`) |
| **Graph Visualization** | Cytoscape.js, React-Cytoscapejs |

---

## 📁 Repository Structure

```
├── .env.example          # Sample environment configuration template
├── submission.yaml       # Hackathon submission metadata
├── openapi.json          # Exported OpenAPI 3.1 schema
├── docs/                 # Documentation (architecture, problem statement, setup guide)
├── demo/                 # Screenshots and demo video references
├── presentation/         # Project slide deck
└── src/
    ├── backend/          # FastAPI backend service, schemas, and Gemini agent
    │   ├── app/
    │   │   ├── api/routes/   # REST API routes (cases, evidence, investigations, reports)
    │   │   ├── core/         # Settings, logging, and error handlers
    │   │   ├── gemini/       # Google Gemini reasoning agent & prompts
    │   │   ├── graph/        # Knowledge graph builders & signal extractors
    │   │   ├── ingestion/    # CSV parsers & entity normalizers
    │   │   └── models/       # Pydantic domain models
    │   └── requirements.txt
    ├── frontend/         # React + Vite forensic intelligence dashboard
    │   ├── src/components/   # Case intake, graph canvas, detail drawers, FIR brief view
    │   └── package.json
    ├── demo-data/        # Jamtara fraud ring syndicate sample dataset
    └── scripts/          # OpenAPI export, demo data generator, test scripts
```

---

## ⚡ How to Run

### 1. Prerequisites & Environment Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/D-aikos/bob-ai-hackathon-The-Exploiters.git
   cd bob-ai-hackathon-The-Exploiters
   ```

2. **Bring your Google Gemini API Key:**
   - Get a free Gemini API key from [Google AI Studio](https://aistudio.google.com/).
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
     *(On Windows PowerShell: `Copy-Item .env.example .env`)*
   - Open `.env` and paste your Gemini API key:
     ```env
     GEMINI_API_KEY=your_actual_gemini_api_key_here
     GEMINI_MODEL=gemini-3.8-flash
     GEMINI_MODE=live
     DEMO_MODE=True
     ```
     > 💡 **Note:** If you want to test offline without an API key, set `GEMINI_MODE=mock` in `.env` for deterministic offline reasoning.

3. **Install Dependencies:**
   - **Backend:**
     ```bash
     pip install -r src/backend/requirements.txt
     ```
   - **Frontend:**
     ```bash
     cd src/frontend
     npm install
     cd ../..
     ```

---

### 2. Commands to Run the Project

Open **two separate terminal windows** from the repository root:

#### 🔹 Terminal 1: Run Backend (FastAPI / Uvicorn)
```bash
python -m uvicorn src.backend.app.main:app --reload --port 8000
```
- **Backend API:** `http://127.0.0.1:8000`
- **Interactive Swagger Docs:** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/health`

#### 🔹 Terminal 2: Run Frontend (React / Vite)
```bash
cd src/frontend && npm run dev
```
- **Frontend Dashboard:** `http://localhost:5173`
- *(API calls from the frontend are automatically proxied to port 8000)*

---

## 🧪 Testing & Verification

```bash
# Verify Gemini API connection
python src/backend/test_gemini_connection.py

# Verify demo data generation
python src/scripts/generate_demo_data.py

# Check hackathon submission compliance
python src/scripts/check_submission.py
```

---

## 🖥️ Demo & Evaluation

1. Open `http://localhost:5173` in your browser.
2. Click **Start Jamtara Syndicate Demo Case** to automatically ingest 458 forensic entities and 365 cross-source links.
3. Observe live investigation progress steps as **Google Gemini** executes forensic reasoning.
4. Interact with the Cytoscape graph: click nodes and edges to inspect citations and evidence sources.
5. Review the **Case Brief & FIR Export** tab for statutory enforcement summaries.

| Artifact | Link |
|---|---|
| 📹 Demo Video | [See demo/demo-video-link.txt](demo/demo-video-link.txt) |
| 🌐 Live Demo | [See demo/live-demo-url.txt](demo/live-demo-url.txt) |
| 🖼️ Screenshots | [See demo/screenshots/](demo/screenshots/) |
| 📊 Presentation | [See presentation/slides.pdf](presentation/slides.pdf) |

---

## ⚠️ Known Limitations

- **API Rate Limits:** Live reasoning requires an active Google Gemini API key. If quota is exceeded, the application gracefully provides mock/cached forensic inferences.
- **Display Optimization:** The Cytoscape canvas graph is optimized for modern desktop browsers (Chrome, Brave, Edge, Firefox).
- **Log Processing Limits:** Current single-batch in-memory ingestion supports up to 10 MB / 50,000 log rows.

---

## 🏅 What We're Most Proud Of

The seamless integration of **deterministic forensic graph algorithms** (Cytoscape.js) with **Google Gemini's reasoning engine**: turning chaotic, disconnected tables of phone records, banking ledgers, and IMEI fingerprints into an explainable, interactive threat network with actionable statutory FIR documentation.
