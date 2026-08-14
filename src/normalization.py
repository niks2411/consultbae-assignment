"""
Normalization module for ConsultBae dataset fields.
Converts raw field values into canonical formats while preserving integrity.
"""

from typing import Tuple, Optional, Any
import re
from datetime import datetime
import pandas as pd


CITY_ALIAS_MAP = {
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "noida": "Noida",
    "pune": "Pune",
    "delhi": "Delhi",
    "new delhi": "New Delhi",
    "delhi ncr": "Delhi NCR",
}

SKILL_CANONICAL_MAP = {
    "fastapi": "FastAPI",
    "mongodb": "MongoDB",
    "rest apis": "REST APIs",
    "rest api": "REST APIs",
    "react": "React",
    "python": "Python",
    "sql": "SQL",
    "zapier": "Zapier",
    "n8n": "n8n",
    "selenium": "Selenium",
    "web scraping": "Web Scraping",
    "docker": "Docker",
    "pandas": "Pandas",
    "langchain": "LangChain",
    "mysql": "MySQL",
    "javascript": "JavaScript",
}


def normalize_email(raw_email: Optional[str]) -> Tuple[str, str]:
    """
    Returns (email_raw, email_normalized).
    """
    if not raw_email or not isinstance(raw_email, str):
        return "", ""
    raw_clean = raw_email.strip()
    norm = raw_clean.lower()
    return raw_clean, norm


def normalize_phone(raw_phone: Any) -> Tuple[str, str]:
    """
    Strips non-digits and standardizes 10-digit national number.
    Returns (phone_raw, phone_normalized).
    """
    if raw_phone is None:
        return "", ""
    
    phone_str = str(raw_phone).strip()
    # Strip decimals if float
    if phone_str.endswith(".0"):
        phone_str = phone_str[:-2]
        
    digits = re.sub(r"\D", "", phone_str)
    
    # Standardize 10-digit Indian numbers
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
        
    return phone_str, digits


def normalize_name(raw_name: Optional[str]) -> Tuple[str, str]:
    """
    Returns (name_raw, name_normalized).
    """
    if not raw_name or not isinstance(raw_name, str):
        return "", ""
    raw_clean = raw_name.strip()
    # Replace multiple spaces
    normalized = re.sub(r"\s+", " ", raw_clean).title()
    return raw_clean, normalized


def normalize_city(raw_city: Optional[str]) -> Tuple[str, str]:
    """
    Normalizes city names and maps known aliases (Gurgaon -> Gurugram, Bangalore -> Bengaluru).
    Returns (city_raw, city_normalized).
    """
    if not raw_city or not isinstance(raw_city, str):
        return "", ""
    raw_clean = raw_city.strip()
    key = raw_clean.lower()
    normalized = CITY_ALIAS_MAP.get(key, raw_clean.title())
    return raw_clean, normalized


def normalize_status(raw_status: Optional[str]) -> Tuple[str, str]:
    """
    Returns (status_raw, status_normalized).
    Canonical states: 'active', 'inactive', 'paused'.
    """
    if not raw_status or not isinstance(raw_status, str):
        return "", ""
    raw_clean = raw_status.strip()
    norm = raw_clean.lower()
    return raw_clean, norm


def normalize_verified(raw_verified: Any) -> Tuple[str, bool]:
    """
    Converts string representations to boolean.
    Returns (verified_raw, verified_boolean).
    """
    if raw_verified is None:
        return "", False
    raw_str = str(raw_verified).strip()
    val_lower = raw_str.lower()
    is_verified = val_lower in ["y", "yes", "true", "1"]
    return raw_str, is_verified


def normalize_date(raw_date: Optional[str]) -> Tuple[str, Optional[str]]:
    """
    Parses various date formats and converts to ISO 8601 (YYYY-MM-DD).
    Returns (date_raw, date_normalized).
    """
    if not raw_date or not isinstance(raw_date, str):
        return "", None
    
    raw_clean = raw_date.strip()
    parsed_date = None

    # Try common formats
    formats = [
        "%d-%m-%Y",     # 24-07-2026
        "%Y-%m-%d",     # 2026-08-08
        "%m/%d/%Y",     # 07/13/2026 or 08/21/2026
        "%d %b %Y",     # 7 Jul 2026 or 22 Jul 2026
        "%Y/%m/%d",
    ]

    for fmt in formats:
        try:
            dt = datetime.strptime(raw_clean, fmt)
            parsed_date = dt.strftime("%Y-%m-%d")
            break
        except ValueError:
            continue

    return raw_clean, parsed_date


def normalize_ctc(raw_ctc: Any) -> Tuple[Optional[float], Optional[float]]:
    """
    Converts CTC from LPA scale (e.g. 4.2) or absolute INR (e.g. 417964) into absolute INR.
    Returns (raw_ctc, current_ctc_inr).
    Rule: If ctc < 100, multiply by 100,000.
    """
    if raw_ctc is None or pd.isna(raw_ctc):
        return None, None
    
    try:
        val = float(raw_ctc)
        if val < 100.0:
            ctc_inr = round(val * 100000.0, 2)
        else:
            ctc_inr = round(val, 2)
        return val, ctc_inr
    except (ValueError, TypeError):
        return None, None


def normalize_rate(raw_rate: Optional[str]) -> Tuple[str, Optional[float], Optional[str]]:
    """
    Parses rates into rate_amount and rate_unit.
    e.g., '1415/hr' -> (1415.0, 'hourly')
          '15k/month' -> (15000.0, 'monthly')
    Returns (rate_raw, rate_amount, rate_unit).
    """
    if not raw_rate or not isinstance(raw_rate, str):
        return "", None, None
    
    raw_clean = raw_rate.strip()
    rate_lower = raw_clean.lower()
    
    amount = None
    unit = None
    
    if "/hr" in rate_lower:
        unit = "hourly"
        num_str = rate_lower.replace("/hr", "").strip()
        try:
            amount = float(num_str)
        except ValueError:
            pass
    elif "month" in rate_lower:
        unit = "monthly"
        num_str = re.sub(r"[/s]*month", "", rate_lower).strip()
        if "k" in num_str:
            num_str = num_str.replace("k", "").strip()
            try:
                amount = float(num_str) * 1000.0
            except ValueError:
                pass
        else:
            try:
                amount = float(num_str)
            except ValueError:
                pass
                
    return raw_clean, amount, unit


def normalize_skills(raw_skills: Optional[str]) -> Tuple[str, str, list]:
    """
    Cleans, deduplicates, and standardizes skill strings.
    Returns (skills_raw, skills_normalized_string, skills_list).
    """
    if not raw_skills or not isinstance(raw_skills, str):
        return "", "", []
    
    raw_clean = raw_skills.strip()
    raw_tokens = [s.strip() for s in raw_clean.split(",") if s.strip()]
    
    normalized_list = []
    seen = set()
    
    for token in raw_tokens:
        token_lower = token.lower()
        canonical = SKILL_CANONICAL_MAP.get(token_lower, token.title())
        if canonical not in seen:
            seen.add(canonical)
            normalized_list.append(canonical)
            
    skills_norm_str = ", ".join(normalized_list)
    return raw_clean, skills_norm_str, normalized_list
