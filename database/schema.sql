-- ConsultBae Unified Database Schema (PostgreSQL / SQLite Compatible)

-- 1. Unified People Table
CREATE TABLE IF NOT EXISTS people (
    person_id VARCHAR(50) PRIMARY KEY,
    canonical_name VARCHAR(255) NOT NULL,
    primary_email VARCHAR(255),
    primary_phone VARCHAR(50),
    canonical_city VARCHAR(100),
    current_ctc_inr NUMERIC(12, 2),
    rate_amount NUMERIC(10, 2),
    rate_unit VARCHAR(50),
    status VARCHAR(50) DEFAULT 'active',
    verified BOOLEAN DEFAULT FALSE,
    skills TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Source Records Table (Auditability & Provenance)
CREATE TABLE IF NOT EXISTS source_records (
    source_record_id VARCHAR(50) PRIMARY KEY,
    person_id VARCHAR(50) NOT NULL REFERENCES people(person_id) ON DELETE CASCADE,
    source_name VARCHAR(100) NOT NULL,
    source_record_key VARCHAR(100) NOT NULL,
    raw_name VARCHAR(255),
    raw_email VARCHAR(255),
    raw_phone VARCHAR(50),
    raw_city VARCHAR(100),
    match_score INTEGER NOT NULL,
    match_level VARCHAR(50) NOT NULL,
    match_reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Person Identity Conflicts Table
CREATE TABLE IF NOT EXISTS person_conflicts (
    conflict_id VARCHAR(50) PRIMARY KEY,
    person_id VARCHAR(50) NOT NULL REFERENCES people(person_id) ON DELETE CASCADE,
    field_name VARCHAR(50) NOT NULL,
    value_a VARCHAR(255),
    value_b VARCHAR(255),
    source_a VARCHAR(100),
    source_b VARCHAR(100),
    resolution_status VARCHAR(50) DEFAULT 'UNRESOLVED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for high-performance querying
CREATE INDEX IF NOT EXISTS idx_people_email ON people(primary_email);
CREATE INDEX IF NOT EXISTS idx_people_phone ON people(primary_phone);
CREATE INDEX IF NOT EXISTS idx_people_city ON people(canonical_city);
CREATE INDEX IF NOT EXISTS idx_source_records_person_id ON source_records(person_id);
CREATE INDEX IF NOT EXISTS idx_source_records_source_name ON source_records(source_name);
CREATE INDEX IF NOT EXISTS idx_conflicts_person_id ON person_conflicts(person_id);

-- 4. Task 3 Audio Submissions Table
CREATE TABLE IF NOT EXISTS audio_submissions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    person_id VARCHAR(50) REFERENCES people(person_id) ON DELETE SET NULL,
    submitted_name VARCHAR(255) NOT NULL,
    submitted_phone VARCHAR(50) NOT NULL,
    audio_url TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    duration_seconds NUMERIC(8, 2) NOT NULL,
    sample_rate_khz NUMERIC(8, 2) NOT NULL,
    bitrate_kbps NUMERIC(8, 2),
    loudness_lufs NUMERIC(6, 2) NOT NULL,
    noise_quality_estimate VARCHAR(100),
    original_filename VARCHAR(255),
    mime_type VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audio_submissions_phone ON audio_submissions(submitted_phone);
CREATE INDEX IF NOT EXISTS idx_audio_submissions_person_id ON audio_submissions(person_id);

