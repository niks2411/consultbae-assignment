# ConsultBae AI Automation Take-Home Assignment

This repository contains the complete codebase and documentation for the ConsultBae AI Automation Analyst / Developer assignment.

---

## Folder Structure

```text
consultbae/
├── backend/                  # Task 3: Flask REST API backend
│   ├── app.py                # Flask server (/api/audio/upload, /api/audio/submissions)
│   ├── config.py             # Config & env setup
│   ├── audio/                # FFmpeg analyzer & file validator
│   └── services/             # Supabase storage & person matching services
├── frontend/                 # Task 3: React web application
│   ├── src/                  # Components, pages, and API service
│   ├── package.json
│   └── vite.config.js
├── data/                     # Raw datasets & cleaned CSV outputs
│   ├── source1_naukri_applicants.csv
│   ├── source2_gig_workers.csv
│   ├── source3_cbnexus_contacts.csv
│   └── cleaned/              # Cleaned output CSV files
├── database/                 # Database schema & setup
│   └── schema.sql            # PostgreSQL schema (people, source_records, person_conflicts, audio_submissions)
├── docs/                     # Reports & Documentation
│   ├── DATA_QUALITY_REPORT.md # Task 4: Data Quality & Anomaly Report
│   ├── DATA_QUALITY_RULES.md  # Data validation and cleaning rules
│   ├── ENTITY_RESOLUTION.md   # 100-point entity matching model
│   ├── ENTITY_MATCHING_REPORT.md # Entity resolution results
│   └── SCALABILITY_ANALYSIS.md# Task 5: Scalability Strategy
├── n8n/                      # Task 2: n8n Workflow Export
│   └── ConsultBae Candidate Search & Shortlisting.json
├── src/                      # Python ETL Pipelines
│   ├── inspect_data.py       # Dataset inspection script
│   ├── validation.py         # Data validation rules
│   ├── normalization.py      # Field normalization utilities
│   ├── clean_data.py         # Data cleaning pipeline
│   ├── entity_resolution.py  # Entity resolution & DB loader
│   └── test_entity_resolution.py # Unit test suite
├── .env                      # Local environment configuration
├── .gitignore                # Git ignore configuration
├── README.md                 # Project overview and run instructions
└── requirements.txt          # Python dependencies
```

---

## Tasks Overview

### Task 1 — Data Ingestion, Cleaning & Entity Resolution
- Ingested 105 raw records across three CSV datasets: Naukri Applicants (42), Gig Workers (32), and CBNexus Contacts (31).
- Added automated validation for planted data issues: reconstructed Isha Chopra's shifted row in Gig Workers, dropped line 16 repeated header in CBNexus, and filtered line 12 blank row in Gig Workers.
- Normalized fields: phone numbers to 10-digit national format, emails to lowercase, city names and aliases (Gurgaon -> Gurugram, Bangalore -> Bengaluru), salary CTC to full annual INR, rates to numeric amounts with hourly/monthly flags, verified flags to booleans, and dates to YYYY-MM-DD.
- Ran a weighted 100-point matching model (+40 Email, +40 Phone, +10 Name, +5 City, +5 Skills) to merge 103 cleaned records into 60 unique person profiles in PostgreSQL (`people` table).
- Saved complete source history (`source_records` table) and identity conflict logs (`person_conflicts` table).

### Task 2 — n8n Low-Code Automation Workflow
- Exported workflow JSON file: `n8n/ConsultBae Candidate Search & Shortlisting.json`
- Built an n8n form trigger workflow that searches candidates by city and required skills, queries PostgreSQL, scores candidate skill matches, and returns sorted candidate recommendations.

### Task 3 — Mini Audio Collection Web Application
- Built a full-stack React frontend (`frontend/`) and Python Flask backend (`backend/app.py`).
- Workers can enter their name and phone number, record audio in the browser or upload an audio file, and submit recordings.
- Backend runs FFmpeg and `ffprobe` to automatically extract:
  - Duration (seconds)
  - Sample Rate (kHz)
  - Bitrate (kbps)
  - Loudness (LUFS / dB)
  - Noise & Quality Estimate
- Includes a second view dashboard listing all submissions with inline audio playback and metadata details.

### Task 4 — Data Quality Report
- Located at `docs/DATA_QUALITY_REPORT.md`.
- Documents all 16 data issue categories and 185 total logged anomalies across the raw datasets following a clear format: Problem -> Example -> Location -> Detection -> Action -> Result.

### Task 5 — Scalability Analysis (Stretch Goal)
- Located at `docs/SCALABILITY_ANALYSIS.md`.
- One-page system design analysis for scaling the audio system to 5,000 gig workers over a weekend (direct object storage uploads, background queue workers, database connection pooling, retries, and cost considerations).

---

## Stuck Log (Engineering Challenges & Solutions)

### Challenge 1: Database Accessibility for External n8n Workflows
- Problem: I started out running PostgreSQL locally on my machine. But when building the n8n automation workflow, n8n needed a way to query candidate records directly. I considered setting up a local tunnel like ngrok, but that meant the entire workflow would break whenever my laptop was offline.
- What I Researched: Searched options for connecting external n8n workflows to PostgreSQL without depending on local tunnels.
- Rejected Options: Rejected keeping the database local with ngrok tunnels, as production automations shouldn't depend on a local machine staying open.
- How I Fixed It: Moved the database to a hosted Supabase PostgreSQL instance. This allowed both the n8n automation and the Task 3 web app backend to query the same hosted PostgreSQL database reliably.

### Challenge 2: Planted CSV Column Shift (Isha Chopra Row)
- Problem: Row 20 in `source2_gig_workers.csv` had unquoted commas inside the skills column (`"react, javascript, mysql"`). Standard CSV parsers split on those commas, shifting skills into the email column and pushing the actual email into the name column.
- What I Researched: Searched how to programmatically detect and fix shifted CSV columns during ETL parsing.
- Rejected Options: Rejected manually editing the raw CSV file, since the assignment specifically tests automated data cleanup. Also rejected dropping the row, since Isha Chopra is a valid record.
- How I Fixed It: Wrote a detection rule in `src/validation.py` checking if the email column contained skill terms while the name column had an `@` symbol. When triggered, the code automatically realigns the displaced values into their correct columns.

### Challenge 3: Browser WebM Audio Extraction & Removing Fake Metrics
- Problem: Browser MediaRecorder can produce WebM files where some metadata, such as duration or bitrate, may not be directly available through a simple ffprobe query.
- What I Researched: Researched FFmpeg filters (`ebur128` for loudness and full-file decoding passes for duration).
- Rejected Options: Initially considered returning default values when FFmpeg couldn't parse a metric. I rejected this because reporting fabricated numbers as real measurements would compromise data accuracy.
- How I Fixed It: Built a two-pass audio analyzer in `backend/audio/analyzer.py` using FFmpeg's `ebur128` loudness filter and frame parsing. If a metric genuinely can't be calculated, the analyzer returns `None` instead of fabricated numbers.


## How to Run Locally

### 1. Requirements
- Python 3.10+
- FFmpeg installed and available on PATH (`ffmpeg`, `ffprobe`)
- Node.js & npm (for React frontend)
- PostgreSQL / Supabase database

### 2. Environment Setup
```powershell
# Create and activate Python virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install Python packages (root ETL pipeline + backend Flask dependencies)
pip install -r requirements.txt
pip install -r backend\requirements.txt
```

### 3. Run Data Cleaning & Entity Resolution Pipeline
```powershell
# Step 1: Run raw data inspection
python src/inspect_data.py

# Step 2: Run data validation & normalization pipeline
python src/clean_data.py

# Step 3: Run unit test suite
python src/test_entity_resolution.py

# Step 4: Run entity resolution & PostgreSQL database loader
python src/entity_resolution.py
```

### 4. Run Task 3 Audio Web App

#### Backend (Flask API)
```powershell
.\venv\Scripts\python.exe backend\app.py
```
Backend runs on `http://localhost:5000`

#### Frontend (React Web App)
```powershell
cd frontend
npm run dev
```
Frontend runs on `http://localhost:3000`
