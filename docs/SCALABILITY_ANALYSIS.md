# Task 5 — Scalability Analysis (5,000 Workers Weekend Launch)

This document provides a simple, one-page system design analysis for scaling the Task 3 audio app to handle 5,000 gig workers submitting recordings over a single weekend. 

Assuming a peak traffic load of around 500 active workers at the same time, here is what would break first in a simple setup and how we would fix it for production.

---

## 1. Audio File Storage

- Cloud Storage: Audio files should never be stored directly on the web server disk. Instead, save uploaded audio files directly to cloud object storage like Supabase Storage, AWS S3, or Cloudflare R2.
- Folder Structure: Store files organized by date and worker ID (e.g. `audio-files/2026/08/15/worker_123.mp3`). Set a retention policy to compress or move older raw files to low-cost archive storage after processing.
- Capacity: 5,000 audio files averaging 5MB each comes out to around 25GB total storage, which cloud storage handles easily.

---

## 2. Handling High Concurrent Uploads

- Direct Presigned Uploads: Instead of sending heavy audio files through our web server, the browser requests a temporary upload URL from the API. The worker's phone then uploads the audio file directly to cloud storage.
- Offloading Server Load: Because audio bytes go straight to cloud storage, our API server only handles tiny text requests, preventing web server crashes during traffic spikes.
- Upload Limits: Enforce a 25MB file size limit, a 2-minute recording limit, and restrict accepted file types to standard audio formats (.mp3, .wav, .m4a, .webm).

---

## 3. Background Audio Processing & Queues

- Why Non-Blocking Matters: Running FFmpeg loudness and metadata extraction during the live upload request will freeze the server and cause timeout errors.
- Background Job Queues: When an audio file finishes uploading to cloud storage, it sends a message to a background queue (like Redis or SQS).
- Worker Nodes: A pool of background Python workers pulls jobs from the queue, runs FFmpeg processing in the background, and updates the PostgreSQL database. The worker gets an instant upload receipt without waiting.

---

## 4. Retries, Errors, and Duplicates

- Retries: If network issues occur or FFmpeg processing fails, background workers automatically retry the job up to 3 times before moving bad files to an error log.
- Duplicate Submissions: Generate a unique fingerprint hash based on the worker's phone number and audio file content. If a worker taps submit multiple times on a slow connection, the system returns the existing submission instead of processing it twice.

---

## 5. Database Optimization (PostgreSQL)

- Connection Pooling: 5,000 workers connecting at once can exceed PostgreSQL's default connection limit. Using a connection pooler (like PgBouncer) in front of PostgreSQL keeps database connections stable.
- Database Indexes: Add database indexes on `submitted_phone`, `person_id`, and `created_at` columns to keep dashboard search queries fast.

---

## 6. System Monitoring

- Status Tracking: Track each submission status in the database (e.g. `PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`).
- Alerts: Set up error logging to notify the team if processing failures or queue backups exceed normal limits.

---

## 7. Cost Considerations

The primary costs for a weekend launch are cloud object storage, network bandwidth, database usage, and background worker compute. Direct uploads and background queue processing prevent server overload and keep compute costs low. Actual expenses depend on total file size, storage retention, and cloud provider pricing.
