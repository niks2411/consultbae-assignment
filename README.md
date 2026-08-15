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
│   ├── schema.sql            # PostgreSQL schema
│   └── consultbae.db         # Local SQLite fallback database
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

### Challenge 1: Planted Unquoted CSV Column Shift (Isha Chopra Row)
- Problem: Line 20 in `source2_gig_workers.csv` had unquoted commas in the skills string (`"react, javascript, mysql"`), causing standard CSV readers to shift values into wrong columns (`email_id` contained skill strings, `worker_name` contained email).
- What I Searched & Asked AI: Prompted AI on *"How to programmatically detect and repair unquoted CSV column shifts without manually editing source CSVs"*.
- Suggestions Rejected: Rejected manually editing the raw CSV because ConsultBae tests automated pipeline handling. Rejected dropping the row because Isha Chopra is a valid record.
- How I Fixed It: Built a validation check in `src/validation.py` checking if `email_id` failed email regex while `worker_name` contained an `@` symbol. When detected, the pipeline automatically shifts fields back into their intended columns.

### Challenge 2: PostgreSQL Connection String Parsing with Password Special Characters
- Problem: Setting `DATABASE_URL` in `.env` with `@` characters in the password caused `psycopg2` connection errors (`socket @24@localhost failed`) because `@` is a standard URL delimiter.
- What I Searched & Asked AI: Checked PostgreSQL URL specifications and asked AI *"Why does psycopg2 fail to parse DATABASE_URL when password contains @ symbol"*.
- Suggestions Rejected: Rejected changing the database password or hardcoding credentials in Python files.
- How I Fixed It: Identified that `@` acts as a URL delimiter, URL-encoded special characters as `%40` in `.env` (`Niks%40%4024`), and added a fallback to local SQLite (`database/consultbae.db`) when `DATABASE_URL` is empty.

### Challenge 3: Extracting Loudness and Duration from Browser WebM Audio Recordings
- Problem: Browser MediaRecorder outputs WebM audio files without fixed container duration headers, causing standard `ffprobe` commands to return `duration=N/A` and missing bitrate.
- What I Searched & Asked AI: Searched FFmpeg docs for *"ffprobe webm audio duration N/A integrated loudness filter ebur128"*.
- Suggestions Rejected: Rejected forcing users to upload WAV files only, as mobile gig workers rely on browser microphone recording.
- How I Fixed It: Created an audio analyzer in `backend/audio/analyzer.py` using FFmpeg's `ebur128` (integrated loudness) filter and frame scanning to extract duration, sample rate, bitrate, and loudness (LUFS/dB).

---

## How to Run Locally

### 1. Requirements
- Python 3.10+
- FFmpeg installed and available on PATH (`ffmpeg`, `ffprobe`)
- Node.js & npm (for React frontend)
- PostgreSQL (or automatic fallback to local SQLite database)

### 2. Environment Setup
```powershell
# Create and activate Python virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt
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
