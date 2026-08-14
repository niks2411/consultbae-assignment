"""
Validation module for ConsultBae raw datasets.
Detects structural anomalies (blank rows, duplicate headers, malformed/shifted columns)
and field-level data quality issues.
"""

from typing import Dict, Any, List, Tuple
import pandas as pd
import re


def validate_naukri_row(row: pd.Series, row_idx: int) -> List[Dict[str, Any]]:
    """Validate a single row from Naukri Applicants dataset."""
    issues = []
    
    # Structural check for blank row
    if row.isna().all():
        issues.append({
            "source": "Naukri Applicants",
            "row_index": row_idx,
            "issue_type": "Completely Blank Row",
            "severity": "CRITICAL",
            "action": "REJECT",
            "details": "All fields are NaN/blank."
        })
        return issues

    # Field-level checks
    # 1. Phone number formatting
    raw_phone = str(row.get("Phone", ""))
    if raw_phone.startswith("91") and len(raw_phone) == 12:
        issues.append({
            "source": "Naukri Applicants",
            "row_index": row_idx,
            "issue_type": "Phone Format (Country Code Prefix)",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"Phone contains 91 prefix: '{raw_phone}'"
        })
    elif raw_phone.startswith("09") or raw_phone.startswith("0"):
        issues.append({
            "source": "Naukri Applicants",
            "row_index": row_idx,
            "issue_type": "Phone Format (Leading Zero)",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"Phone contains leading zero: '{raw_phone}'"
        })

    # 2. Current CTC scale check
    raw_ctc = row.get("Current CTC")
    if pd.notna(raw_ctc):
        try:
            ctc_val = float(raw_ctc)
            if ctc_val < 100:
                issues.append({
                    "source": "Naukri Applicants",
                    "row_index": row_idx,
                    "issue_type": "Current CTC Scale (LPA Unit)",
                    "severity": "MEDIUM",
                    "action": "NORMALIZE",
                    "details": f"CTC is represented in LPA scale ({ctc_val}), needs conversion to absolute INR."
                })
        except ValueError:
            issues.append({
                "source": "Naukri Applicants",
                "row_index": row_idx,
                "issue_type": "Invalid CTC Format",
                "severity": "HIGH",
                "action": "FLAG",
                "details": f"Could not parse CTC value: '{raw_ctc}'"
            })

    # 3. Applied Date format check
    raw_date = str(row.get("Applied Date", ""))
    if pd.notna(raw_date):
        if "/" in raw_date:
            issues.append({
                "source": "Naukri Applicants",
                "row_index": row_idx,
                "issue_type": "Date Format (MM/DD/YYYY)",
                "severity": "LOW",
                "action": "NORMALIZE",
                "details": f"Date formatted with slashes: '{raw_date}'"
            })
        elif any(month in raw_date for month in ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]):
            issues.append({
                "source": "Naukri Applicants",
                "row_index": row_idx,
                "issue_type": "Date Format (Text Month)",
                "severity": "LOW",
                "action": "NORMALIZE",
                "details": f"Date formatted with text month: '{raw_date}'"
            })

    # 4. City casing/whitespace check
    raw_city = str(row.get("City", ""))
    if raw_city != raw_city.strip() or raw_city != raw_city.title():
        issues.append({
            "source": "Naukri Applicants",
            "row_index": row_idx,
            "issue_type": "City Casing / Whitespace",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"City has irregular casing/whitespace: '{raw_city}'"
        })

    return issues


def validate_gig_worker_row(row: pd.Series, row_idx: int) -> Tuple[List[Dict[str, Any]], str]:
    """
    Validate a single row from Gig Workers dataset.
    Returns (issues, status) where status can be 'VALID', 'BLANK', 'MALFORMED', 'REPAIRED'.
    """
    issues = []
    status = "VALID"

    # Check for completely blank row
    if row.isna().all() or (row.astype(str).str.strip() == "").all():
        issues.append({
            "source": "Gig Workers",
            "row_index": row_idx,
            "issue_type": "Completely Blank Row",
            "severity": "CRITICAL",
            "action": "REJECT",
            "details": "Row has all NaN / empty values (Line 12 in raw CSV)."
        })
        return issues, "BLANK"

    # Check for shifted/malformed row (like Isha Chopra row 20 in raw CSV)
    email_val = str(row.get("email_id", "")).strip()
    name_val = str(row.get("worker_name", "")).strip()

    # Detect if skills are in email_id and email is in worker_name
    if "@" not in email_val and "@" in name_val:
        issues.append({
            "source": "Gig Workers",
            "row_index": row_idx,
            "issue_type": "Shifted / Malformed Columns",
            "severity": "HIGH",
            "action": "REPAIR",
            "details": f"Column values shifted: email_id='{email_val}', worker_name='{name_val}'."
        })
        status = "MALFORMED"

    # Rate format check
    raw_rate = str(row.get("rate", "")).strip()
    if "k/month" in raw_rate.lower():
        issues.append({
            "source": "Gig Workers",
            "row_index": row_idx,
            "issue_type": "Rate Unit (Monthly k-notation)",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"Rate expressed as monthly k-notation: '{raw_rate}'"
        })
    elif "/hr" in raw_rate.lower():
        issues.append({
            "source": "Gig Workers",
            "row_index": row_idx,
            "issue_type": "Rate Unit (Hourly)",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"Rate expressed as hourly rate: '{raw_rate}'"
        })

    # Status casing check
    raw_status = str(row.get("status", "")).strip()
    if raw_status and raw_status not in ["active", "inactive", "paused"]:
        issues.append({
            "source": "Gig Workers",
            "row_index": row_idx,
            "issue_type": "Status Casing Variation",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"Status has irregular casing: '{raw_status}'"
        })

    # Email casing check
    if email_val != email_val.lower() and "@" in email_val:
        issues.append({
            "source": "Gig Workers",
            "row_index": row_idx,
            "issue_type": "Email Uppercase Casing",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"Email contains uppercase characters: '{email_val}'"
        })

    return issues, status


def validate_cbnexus_row(row: pd.Series, row_idx: int) -> Tuple[List[Dict[str, Any]], str]:
    """
    Validate a single row from CBNexus Contacts dataset.
    Returns (issues, status) where status can be 'VALID', 'DUPLICATE_HEADER'.
    """
    issues = []
    name_val = str(row.get("Name", "")).strip()
    phone_val = str(row.get("Phone Number", "")).strip()

    # Check for duplicate header row
    if name_val == "Name" and phone_val == "Phone Number":
        issues.append({
            "source": "CBNexus Contacts",
            "row_index": row_idx,
            "issue_type": "Duplicate Header Row",
            "severity": "HIGH",
            "action": "REJECT",
            "details": "Header row repeated inside data body (Line 16 in raw CSV)."
        })
        return issues, "DUPLICATE_HEADER"

    # Name casing check
    if name_val.isupper():
        issues.append({
            "source": "CBNexus Contacts",
            "row_index": row_idx,
            "issue_type": "Name ALL-CAPS Casing",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"Name is entirely uppercase: '{name_val}'"
        })

    # Verified value check
    raw_verified = str(row.get("Verified", "")).strip()
    if raw_verified in ["Y", "Yes", "yes", "N", "No"]:
        issues.append({
            "source": "CBNexus Contacts",
            "row_index": row_idx,
            "issue_type": "Verified String Value",
            "severity": "LOW",
            "action": "NORMALIZE",
            "details": f"Verified field contains string boolean: '{raw_verified}'"
        })

    return issues, "VALID"
