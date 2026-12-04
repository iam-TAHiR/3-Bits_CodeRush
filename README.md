# SAKHI — Voice-First Household Prioritization & ASHA Workflow Assistant

SAKHI is a local-first web application built with **FastAPI**, **SQLite**, and **HTML/CSS/Vanilla JavaScript** to help ASHA healthcare workers prioritize households, plan and document field visits, track follow-ups, and use multilingual voice automation powered by **Sarvam AI**.

---

## Project Structure
---
text
Sakhi_For_Asha/
├── backend/
│   ├── asha_data.db              # SQLite database (households, pregnancies, children, visits, workers)
│   ├── backend.py                # Core SQLite & clinical flag/metrics logic
│   ├── pdf_helper.py             # PDF report generation and formatting
│   ├── pdf_api_link.py           # PDF reporting API endpoints
│   └── vacs.json                 # Vaccination schedule reference
├── frontend/
│   ├── index.html                # Single-page application UI (Desktop & Mobile views)
│   ├── app.js                    # Application controller, i18n (EN/HI/KN), voice & form automation
│   └── style.css                 # Responsive styling
├── src/
│   ├── api_link.py               # FastAPI server, REST API routes & static frontend serving
│   ├── prioritization.py         # Deterministic rule-based household prioritization engine
│   ├── sarvam_service.py         # Sarvam AI STT (saaras:v4), TTS (bulbul:v3), Translate (mayura:v1), Chat (sarvam-105b)
│   ├── multilingual_nlp.py       # Kannada / Hindi / English script detection & Indic field extraction
│   ├── voice_form_extractor.py   # Schema-aware voice-to-form field mapping
│   ├── voice_service.py          # Transcript parsing, date resolution & danger-sign detection
│   ├── voice_action_service.py   # Action previews & confirmation-gated database updates
│   └── chatbot_service.py        # Page-aware contextual AI assistant grounded in SQLite & NHM KB
├── .env                          # Local environment variables (keep private)
├── .env.example                  # Environment template
├── run.py                        # Optional startup helper
├── test_integration.py           # End-to-end integration test suite
└── README.md
---

## Setup & Running Locally

### 1. Configure Environment Variables

Copy Key to .env (if not already created) and set your Sarvam AI subscription key:

env
SARVAM_API_KEY=your_sarvam_api_key_here
SARVAM_STT_MODEL=saaras:v4
SARVAM_TTS_MODEL=bulbul:v3


### 2. Start the Server

From the project root:

powershell
uvicorn src.api_link:app --host 127.0.0.1 --port 8000


Open *http://127.0.0.1:8000* in your browser.

### 3. Demo Login

- *Phone Number:* 9876543210
- *Password:* pass12

---

## Key Capabilities

- *Household Priority Summary & Visits Queue*: Rule-based ranking (RED Immediate Escalation, ORANGE High Priority, YELLOW Overdue/Due Today, GREEN Routine) with plain-language explanations and missing-data verification warnings.
- *Multilingual UI: Instant switching between **English, **हिन्दी (Hindi), and **ಕನ್ನಡ (Kannada)* from the top toolbar.
- *Voice-First Form Filling: Inside **Maternal Health* or *Vaccine Tracker* registration forms, tap *Voice* to dictate details in Kannada, Hindi, or English, merge across multiple recordings, edit, and save to SQLite.
- *Page-Aware AI Assistant: On **Home, **Alerts, and **AI Chatbot, ask natural questions about pending tasks, alerts, or selected beneficiaries, with optional explicit **Share Current Tab* context and *Sarvam TTS* audio playback.

---

## PDF Reporting System

SAKHI includes a PDF-based reporting module that converts beneficiary records, household information, maternal health data, vaccination records, and field-visit information into structured, downloadable reports.

The reporting system uses *ReportLab* for PDF generation and *SQLite* as its data source. Reports are generated dynamically using the latest available records in the ASHA database.

### Reporting Architecture

- *pdf_helper.py*: Contains the PDF generation functions, database queries, report layouts, tables, and formatting.
- *pdf_api_link.py*: Exposes FastAPI endpoints for requesting and downloading PDF reports.
- *asha_data.db*: Shared SQLite database used by the main application and reporting module.
- *StreamingResponse*: Streams generated PDF files to the browser without requiring permanent PDF files to be stored on disk.

### Available Reports

#### 1. Individual Beneficiary Reports

- *Child Profile Report*: Individual child information and associated records.
- *Mother Profile Report*: Individual maternal health and pregnancy information.

#### 2. Complete Database Reports

- *Children Records Report*: Consolidated table of registered children.
- *Household Records Report*: Complete household information.
- *Pregnancy Records Report*: Consolidated pregnancy records.
- *Visit Records Report*: Complete field-visit records.

#### 3. Vaccination Reports

- *Children Vaccination Report*: Child vaccination information and vaccination tracking.
- *Mother Vaccination Report*: Maternal vaccination information.

#### 4. Consolidated and Monitoring Reports

- *Household Consolidated Profile*: Combined household information and associated beneficiary records.
- *Pregnancy Status Report*: Pregnancy records organized by status.
- *Individual Visit Report*: Detailed report for a selected field visit.
- *Visit Flag Report*: Visit records organized by priority or clinical flag.

### PDF Generation Workflow

1. The user selects a report from the reporting interface.
2. The frontend sends a request to the corresponding FastAPI reporting endpoint.
3. The API validates the request and ensures the database is available.
4. The relevant PDF generation function retrieves the required information from SQLite.
5. ReportLab generates the PDF document.
6. FastAPI streams the generated PDF to the browser with the appropriate filename and PDF content type.

### Reporting Features

- *Dynamic PDF Generation*: Generates reports using current database records.
- *Individual Beneficiary Selection*: Generate child and mother profile reports using a beneficiary ID.
- *Structured Data Presentation*: Organizes records into readable tables and individual profiles.
- *Database Integration*: Reads directly from the application's SQLite database.
- *Downloadable Reports*: Returns generated PDFs through FastAPI streaming responses.
- *Error Handling*: Handles missing database files, invalid beneficiary records, and PDF generation failures.

---

## Verification

Run the end-to-end integration test suite from the project root:

powershell
python test_integration.py
## Verification

Run the end-to-end integration test suite from the project root:

```powershell
python test_integration.py
```
