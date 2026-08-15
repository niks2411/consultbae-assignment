import os
import tempfile
import psycopg2
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

from config import Config
from audio.validator import validate_submission_inputs
from audio.analyzer import analyze_audio_file
from services.person_matcher import match_person_by_phone_or_name
from services.supabase_client import upload_audio_to_storage, save_submission_metadata, get_all_submissions

def init_db_tables():
    """Ensures audio_submissions table exists in PostgreSQL database."""
    db_url = Config.DATABASE_URL
    if not db_url:
        return
    try:
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()
        cursor.execute("""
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
        """)
        conn.commit()
        cursor.close()
        conn.close()
        print("[Database] Verified audio_submissions table exists.")
    except Exception as e:
        print(f"[Database] Warning initializing table: {e}")

def create_app():
    app = Flask(__name__, static_folder='static')
    app.config.from_object(Config)

    # Enable CORS for frontend integration
    CORS(app)

    # Ensure DB tables exist
    init_db_tables()

    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            "status": "ok",
            "message": "Task 3 Audio Collection API is running"
        }), 200

    @app.route('/api/audio/upload', methods=['POST'])
    def handle_audio_upload():
        """
        Receives multipart form data:
        - name: string
        - phone: string
        - audio: binary audio file
        """
        try:
            name = request.form.get('name', '').strip()
            phone = request.form.get('phone', '').strip()
            file = request.files.get('audio')

            # 1. Input Validation
            is_valid, err_msg = validate_submission_inputs(name, phone, file)
            if not is_valid:
                return jsonify({"success": False, "error": err_msg}), 400

            filename = secure_filename(file.filename)
            temp_dir = tempfile.mkdtemp()
            temp_file_path = os.path.join(temp_dir, filename)

            # 2. Save temporary file for FFmpeg analysis
            file.save(temp_file_path)

            try:
                # 3. Audio Metadata & Loudness Extraction (ffprobe + ffmpeg)
                metrics = analyze_audio_file(temp_file_path)

                # 4. Upload Audio to Supabase Storage
                audio_url, storage_path = upload_audio_to_storage(
                    temp_file_path,
                    filename,
                    file.mimetype or "audio/webm"
                )

                # 5. Match against Task 1 people database
                matched_person_id = match_person_by_phone_or_name(phone, name)

                # 6. Save metadata to Supabase PostgreSQL database
                submission_payload = {
                    "person_id": matched_person_id,
                    "submitted_name": name,
                    "submitted_phone": phone,
                    "audio_url": audio_url,
                    "storage_path": storage_path,
                    "duration_seconds": metrics["duration_seconds"],
                    "sample_rate_khz": metrics["sample_rate_khz"],
                    "bitrate_kbps": metrics["bitrate_kbps"],
                    "loudness_lufs": metrics["loudness_lufs"],
                    "noise_quality_estimate": metrics["noise_quality_estimate"],
                    "original_filename": filename,
                    "mime_type": file.mimetype or "audio/webm"
                }

                saved_record = save_submission_metadata(submission_payload)

                return jsonify({
                    "success": True,
                    "message": "Audio processed and stored successfully.",
                    "submission": saved_record
                }), 201

            finally:
                # Cleanup temp file
                if os.path.exists(temp_file_path):
                    os.remove(temp_file_path)
                if os.path.exists(temp_dir):
                    os.rmdir(temp_dir)

        except Exception as e:
            print(f"[UploadError] Exception handling upload: {e}")
            return jsonify({
                "success": False,
                "error": f"Audio processing failed: {str(e)}"
            }), 500

    @app.route('/api/audio/submissions', methods=['GET'])
    def get_submissions():
        """Returns all audio submissions stored in the database."""
        try:
            submissions = get_all_submissions()
            return jsonify({
                "success": True,
                "count": len(submissions),
                "submissions": submissions
            }), 200
        except Exception as e:
            return jsonify({
                "success": False,
                "error": f"Failed to retrieve submissions: {str(e)}"
            }), 500

    # Route for serving local fallback static audio files with HTTP range streaming support
    @app.route('/static/audio_files/<filename>')
    def serve_audio_file(filename):
        static_dir = os.path.join(app.root_path, 'static', 'audio_files')
        mimetype = None
        if filename.endswith('.webm'):
            mimetype = 'audio/webm'
        elif filename.endswith('.mp3'):
            mimetype = 'audio/mpeg'
        elif filename.endswith('.wav'):
            mimetype = 'audio/wav'
        elif filename.endswith('.m4a') or filename.endswith('.aac'):
            mimetype = 'audio/mp4'
        return send_from_directory(static_dir, filename, mimetype=mimetype, conditional=True)

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('FLASK_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
