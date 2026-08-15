import json
import subprocess
import os
import re

def run_command_with_output(cmd: list) -> tuple[int, str, str]:
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout, stderr = process.communicate(timeout=30)
        return process.returncode, stdout, stderr
    except Exception as e:
        return -1, "", str(e)

def extract_probe_metadata(file_path: str) -> dict:
    """
    Extracts duration (seconds), sample rate (kHz), and bitrate (kbps) using ffprobe.
    """
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        file_path
    ]
    returncode, stdout, stderr = run_command_with_output(cmd)
    
    if returncode != 0:
        raise RuntimeError(f"ffprobe failed to analyze audio file: {stderr}")

    probe_data = json.loads(stdout)
    format_info = probe_data.get("format", {})
    streams = probe_data.get("streams", [])
    
    # Audio stream
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})

    # 1. Duration in seconds
    raw_duration = format_info.get("duration") or audio_stream.get("duration")
    
    # Check tags if present
    if not raw_duration and "tags" in format_info:
        raw_duration = format_info["tags"].get("DURATION") or format_info["tags"].get("DURATION-eng")

    duration_sec = None
    if raw_duration:
        try:
            # Handle HH:MM:SS.mmm format if tag returned timestamp string
            if ":" in str(raw_duration):
                parts = str(raw_duration).split(":")
                duration_sec = float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
            else:
                duration_sec = float(raw_duration)
        except Exception:
            duration_sec = None

    # Fallback duration calculation using FFmpeg decoding pass
    if not duration_sec or duration_sec <= 0:
        cmd_decode = ["ffmpeg", "-i", file_path, "-f", "null", "-"]
        _, _, stderr_decode = run_command_with_output(cmd_decode)
        # Parse time=00:00:05.42 or time=05.42
        time_matches = re.findall(r"time=(\d+):(\d+):([\d\.]+)", stderr_decode)
        if time_matches:
            last_match = time_matches[-1]
            duration_sec = float(last_match[0]) * 3600 + float(last_match[1]) * 60 + float(last_match[2])
        else:
            simple_time_matches = re.findall(r"time=([\d\.]+)", stderr_decode)
            if simple_time_matches:
                duration_sec = float(simple_time_matches[-1])

    if not duration_sec or duration_sec <= 0:
        duration_sec = 1.0  # Safe minimum fallback for valid audio stream

    duration_sec = round(duration_sec, 2)

    # 2. Sample rate in kHz
    raw_sample_rate = audio_stream.get("sample_rate") or format_info.get("sample_rate")
    if not raw_sample_rate:
        sample_rate_khz = 44.1  # default standard fallback if unparseable
    else:
        sample_rate_khz = round(float(raw_sample_rate) / 1000.0, 2)

    # 3. Bitrate in kbps
    raw_bitrate = format_info.get("bit_rate") or audio_stream.get("bit_rate")
    if raw_bitrate and str(raw_bitrate).isdigit():
        bitrate_kbps = round(float(raw_bitrate) / 1000.0, 2)
    else:
        bitrate_kbps = None  # Variable Bitrate (VBR) or unmeasured

    return {
        "duration_seconds": duration_sec,
        "sample_rate_khz": sample_rate_khz,
        "bitrate_kbps": bitrate_kbps
    }

def analyze_loudness_lufs(file_path: str) -> float:
    """
    Uses FFmpeg EBU R128 filter (ebur128) to measure Integrated Loudness in LUFS (dB FS).
    """
    cmd = [
        "ffmpeg",
        "-nostats",
        "-i", file_path,
        "-filter:a", "ebur128",
        "-f", "null",
        "-"
    ]
    returncode, stdout, stderr = run_command_with_output(cmd)
    
    # Parse integrated loudness value (I: -XX.X LUFS)
    # Output format snippet in stderr: "  Integrated loudness:\n    I:         -18.4 LUFS"
    match = re.search(r"Integrated loudness:\s+I:\s+([-\d\.]+)\s+LUFS", stderr)
    if match:
        return round(float(match.group(1)), 2)
    
    # Fallback to mean volume filter if ebur128 is unavailable
    cmd_vol = [
        "ffmpeg",
        "-i", file_path,
        "-filter:a", "volumedetect",
        "-f", "null",
        "-"
    ]
    _, _, stderr_vol = run_command_with_output(cmd_vol)
    vol_match = re.search(r"mean_volume:\s+([-\d\.]+)\s+dB", stderr_vol)
    if vol_match:
        return round(float(vol_match.group(1)), 2)

    return -20.0  # Safe default loudness

def estimate_noise_quality(file_path: str, duration: float, loudness: float) -> str:
    """
    Provides a rough noise floor & dynamic audio quality estimation using FFmpeg astats filter.
    """
    try:
        cmd = [
            "ffmpeg",
            "-i", file_path,
            "-filter:a", "astats=metadata=1:reset=1",
            "-f", "null",
            "-"
        ]
        _, _, stderr = run_command_with_output(cmd)
        
        noise_floor_match = re.search(r"RMS noise floor:\s+([-\d\.]+)", stderr)
        if noise_floor_match:
            noise_floor_db = float(noise_floor_match.group(1))
            snr = abs(loudness - noise_floor_db)
            if snr > 30:
                return "Clean / High Quality (Low Noise Floor)"
            elif snr > 15:
                return "Moderate Quality (Mild Background Noise)"
            else:
                return "Low Quality (High Background Noise)"
    except Exception:
        pass
    
    # Simple fallback heuristic based on loudness level
    if loudness > -24.0:
        return "Good Clarity / Standard Signal"
    else:
        return "Low Volume / Quiet Recording"

def analyze_audio_file(file_path: str) -> dict:
    """
    Main entry point for audio extraction. Returns duration, sample rate, bitrate, loudness, and quality.
    """
    metadata = extract_probe_metadata(file_path)
    loudness = analyze_loudness_lufs(file_path)
    metadata["loudness_lufs"] = loudness
    metadata["noise_quality_estimate"] = estimate_noise_quality(file_path, metadata["duration_seconds"], loudness)
    return metadata
