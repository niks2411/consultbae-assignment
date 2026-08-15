import os

ALLOWED_EXTENSIONS = {'mp3', 'wav', 'ogg', 'm4a', 'flac', 'aac', 'webm', 'wma', 'opus'}

def is_allowed_audio_file(filename: str) -> bool:
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS

def validate_submission_inputs(name: str, phone: str, file) -> tuple[bool, str]:
    if not name or not name.strip():
        return False, "Name is required."
    if not phone or not phone.strip():
        return False, "Phone number is required."
    if not file or file.filename == '':
        return False, "Audio file is required."
    if not is_allowed_audio_file(file.filename):
        return False, f"Invalid audio format. Allowed formats: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
    return True, ""
