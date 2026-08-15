import os
import uuid
import time
import psycopg2
from psycopg2.extras import RealDictCursor
from config import Config

def init_supabase():
    if Config.SUPABASE_URL and Config.SUPABASE_KEY and "your-supabase" not in Config.SUPABASE_URL:
        try:
            from supabase import create_client
            return create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
        except Exception as e:
            print(f"[SupabaseClient] Warning initializing SDK: {e}")
    return None

def upload_audio_to_storage(file_path: str, original_filename: str, mime_type: str) -> tuple[str, str]:
    """
    Uploads audio file to Supabase Storage bucket 'audio-files'.
    Returns (public_audio_url, storage_path).
    Falls back gracefully to local static serving if Supabase Storage is not configured.
    """
    supabase = init_supabase()
    file_ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'webm'
    storage_path = f"submissions/{int(time.time())}_{uuid.uuid4().hex[:8]}.{file_ext}"

    if supabase:
        try:
            bucket_name = Config.SUPABASE_STORAGE_BUCKET
            with open(file_path, 'rb') as f:
                res = supabase.storage.from_(bucket_name).upload(
                    path=storage_path,
                    file=f,
                    file_options={"content-type": mime_type or "audio/webm"}
                )
            
            # Get public URL
            public_url = supabase.storage.from_(bucket_name).get_public_url(storage_path)
            return public_url, storage_path
        except Exception as e:
            print(f"[SupabaseClient] Storage upload error: {e}")

    # Fallback / Local serving path
    local_uploads_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "audio_files")
    os.makedirs(local_uploads_dir, exist_ok=True)
    target_local_file = os.path.join(local_uploads_dir, os.path.basename(storage_path))
    
    with open(file_path, 'rb') as src, open(target_local_file, 'wb') as dst:
        dst.write(src.read())

    local_url = f"/static/audio_files/{os.path.basename(storage_path)}"
    return local_url, storage_path

def save_submission_metadata(data: dict) -> dict:
    """
    Saves audio submission record to Supabase PostgreSQL audio_submissions table.
    """
    db_url = Config.DATABASE_URL
    if not db_url:
        raise ValueError("DATABASE_URL is not set.")

    conn = psycopg2.connect(db_url)
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    insert_query = """
        INSERT INTO audio_submissions (
            person_id, submitted_name, submitted_phone, audio_url, storage_path,
            duration_seconds, sample_rate_khz, bitrate_kbps, loudness_lufs,
            noise_quality_estimate, original_filename, mime_type
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING *;
    """

    cursor.execute(insert_query, (
        data.get("person_id"),
        data["submitted_name"],
        data["submitted_phone"],
        data["audio_url"],
        data["storage_path"],
        data["duration_seconds"],
        data["sample_rate_khz"],
        data.get("bitrate_kbps"),
        data["loudness_lufs"],
        data.get("noise_quality_estimate"),
        data.get("original_filename"),
        data.get("mime_type")
    ))

    new_record = cursor.fetchone()
    conn.commit()
    cursor.close()
    conn.close()
    return dict(new_record)

def get_all_submissions() -> list:
    """
    Retrieves all audio submissions from audio_submissions table ordered by created_at DESC.
    """
    db_url = Config.DATABASE_URL
    if not db_url:
        return []

    conn = psycopg2.connect(db_url)
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    query = """
        SELECT 
            id, person_id, submitted_name, submitted_phone, audio_url, storage_path,
            duration_seconds, sample_rate_khz, bitrate_kbps, loudness_lufs,
            noise_quality_estimate, original_filename, mime_type, created_at
        FROM audio_submissions
        ORDER BY created_at DESC;
    """

    cursor.execute(query)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    
    # Convert timestamps and UUIDs to string for JSON serialization
    results = []
    for r in rows:
        item = dict(r)
        item['id'] = str(item['id'])
        if item.get('created_at'):
            item['created_at'] = item['created_at'].isoformat()
        results.append(item)

    return results
