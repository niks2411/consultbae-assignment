"""
Clean Data Pipeline Orchestrator for ConsultBae Assignment.
Processes 3 raw CSV datasets, validates schema/structure, repairs malformed records,
applies field normalization, writes cleaned CSVs to data/cleaned/, and generates docs/DATA_QUALITY_REPORT.md.
"""

from pathlib import Path
import pandas as pd
from typing import List, Dict, Any, Tuple

from validation import validate_naukri_row, validate_gig_worker_row, validate_cbnexus_row
from normalization import (
    normalize_email,
    normalize_phone,
    normalize_name,
    normalize_city,
    normalize_status,
    normalize_verified,
    normalize_date,
    normalize_ctc,
    normalize_rate,
    normalize_skills,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CLEANED_DIR = DATA_DIR / "cleaned"
DOCS_DIR = BASE_DIR / "docs"

# Ensure directories exist
CLEANED_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)


def process_naukri_applicants() -> Tuple[pd.DataFrame, List[Dict[str, Any]], Dict[str, int]]:
    """Process Source 1: Naukri Applicants."""
    filepath = DATA_DIR / "source1_naukri_applicants.csv"
    df = pd.read_csv(filepath)
    
    issues_log = []
    cleaned_rows = []
    
    stats = {
        "raw_records": len(df),
        "valid_records": 0,
        "repaired_records": 0,
        "rejected_records": 0,
        "issues_detected": 0
    }
    
    for idx, row in df.iterrows():
        row_issues = validate_naukri_row(row, idx + 2) # +2 for 1-based header index
        issues_log.extend(row_issues)
        
        # Check if rejected (blank row)
        if any(i["action"] == "REJECT" for i in row_issues):
            stats["rejected_records"] += 1
            continue

        # Normalization
        full_name_raw, full_name_norm = normalize_name(row.get("Full Name"))
        email_raw, email_norm = normalize_email(row.get("Email"))
        phone_raw, phone_norm = normalize_phone(row.get("Phone"))
        city_raw, city_norm = normalize_city(row.get("City"))
        exp_years = float(row.get("Experience (Years)")) if pd.notna(row.get("Experience (Years)")) else None
        ctc_raw, ctc_inr = normalize_ctc(row.get("Current CTC"))
        date_raw, date_norm = normalize_date(row.get("Applied Date"))
        skills_raw, skills_norm, _ = normalize_skills(row.get("Skills"))

        cleaned_rows.append({
            "source_id": f"NAUKRI_{idx+1:03d}",
            "full_name_raw": full_name_raw,
            "full_name": full_name_norm,
            "email_raw": email_raw,
            "email": email_norm,
            "phone_raw": phone_raw,
            "phone": phone_norm,
            "city_raw": city_raw,
            "city": city_norm,
            "experience_years": exp_years,
            "ctc_raw": ctc_raw,
            "current_ctc_inr": ctc_inr,
            "applied_date_raw": date_raw,
            "applied_date": date_norm,
            "skills_raw": skills_raw,
            "skills": skills_norm,
        })
        stats["valid_records"] += 1

    stats["issues_detected"] = len(issues_log)
    cleaned_df = pd.DataFrame(cleaned_rows)
    return cleaned_df, issues_log, stats


def process_gig_workers() -> Tuple[pd.DataFrame, List[Dict[str, Any]], Dict[str, int]]:
    """Process Source 2: Gig Workers."""
    filepath = DATA_DIR / "source2_gig_workers.csv"
    df = pd.read_csv(filepath)
    
    issues_log = []
    cleaned_rows = []
    
    stats = {
        "raw_records": len(df),
        "valid_records": 0,
        "repaired_records": 0,
        "rejected_records": 0,
        "issues_detected": 0
    }
    
    for idx, row in df.iterrows():
        row_issues, status = validate_gig_worker_row(row, idx + 2)
        issues_log.extend(row_issues)

        if status == "BLANK":
            stats["rejected_records"] += 1
            continue

        # Handle shifted/malformed record (Isha Chopra row)
        if status == "MALFORMED":
            stats["repaired_records"] += 1
            # Unshift values
            email_val = str(row.get("worker_name", "")).strip()
            name_val = str(row.get("rate", "")).strip()
            rate_val = str(row.get("location", "")).strip()
            city_val = str(row.get("status", "")).strip()
            status_val = str(row.get("skill_tags", "")).strip()
            skills_val = str(row.get("email_id", "")).strip()
        else:
            email_val = row.get("email_id")
            name_val = row.get("worker_name")
            rate_val = row.get("rate")
            city_val = row.get("location")
            status_val = row.get("status")
            skills_val = row.get("skill_tags")

        email_raw, email_norm = normalize_email(email_val)
        name_raw, name_norm = normalize_name(name_val)
        rate_raw, rate_amount, rate_unit = normalize_rate(rate_val)
        city_raw, city_norm = normalize_city(city_val)
        status_raw, status_norm = normalize_status(status_val)
        skills_raw, skills_norm, _ = normalize_skills(skills_val)

        cleaned_rows.append({
            "source_id": f"GIG_{idx+1:03d}",
            "worker_name_raw": name_raw,
            "worker_name": name_norm,
            "email_raw": email_raw,
            "email": email_norm,
            "rate_raw": rate_raw,
            "rate_amount": rate_amount,
            "rate_unit": rate_unit,
            "location_raw": city_raw,
            "location": city_norm,
            "status_raw": status_raw,
            "status": status_norm,
            "skill_tags_raw": skills_raw,
            "skills": skills_norm,
            "is_repaired": (status == "MALFORMED")
        })
        stats["valid_records"] += 1

    stats["issues_detected"] = len(issues_log)
    cleaned_df = pd.DataFrame(cleaned_rows)
    return cleaned_df, issues_log, stats


def process_cbnexus_contacts() -> Tuple[pd.DataFrame, List[Dict[str, Any]], Dict[str, int]]:
    """Process Source 3: CBNexus Contacts."""
    filepath = DATA_DIR / "source3_cbnexus_contacts.csv"
    df = pd.read_csv(filepath)
    
    issues_log = []
    cleaned_rows = []
    
    stats = {
        "raw_records": len(df),
        "valid_records": 0,
        "repaired_records": 0,
        "rejected_records": 0,
        "issues_detected": 0
    }
    
    for idx, row in df.iterrows():
        row_issues, status = validate_cbnexus_row(row, idx + 2)
        issues_log.extend(row_issues)

        if status == "DUPLICATE_HEADER":
            stats["rejected_records"] += 1
            continue

        name_raw, name_norm = normalize_name(row.get("Name"))
        phone_raw, phone_norm = normalize_phone(row.get("Phone Number"))
        city_raw, city_norm = normalize_city(row.get("City"))
        verified_raw, verified_bool = normalize_verified(row.get("Verified"))
        
        projects_completed = None
        if pd.notna(row.get("Projects Completed")):
            try:
                projects_completed = int(row.get("Projects Completed"))
            except ValueError:
                pass

        cleaned_rows.append({
            "source_id": f"CBNEXUS_{idx+1:03d}",
            "name_raw": name_raw,
            "name": name_norm,
            "phone_raw": phone_raw,
            "phone": phone_norm,
            "city_raw": city_raw,
            "city": city_norm,
            "verified_raw": verified_raw,
            "verified": verified_bool,
            "projects_completed": projects_completed
        })
        stats["valid_records"] += 1

    stats["issues_detected"] = len(issues_log)
    cleaned_df = pd.DataFrame(cleaned_rows)
    return cleaned_df, issues_log, stats


def generate_markdown_report(
    naukri_stats: Dict[str, int],
    gig_stats: Dict[str, int],
    cbnexus_stats: Dict[str, int],
    all_issues: List[Dict[str, Any]]
):
    """Generate docs/DATA_QUALITY_REPORT.md."""
    total_raw = naukri_stats["raw_records"] + gig_stats["raw_records"] + cbnexus_stats["raw_records"]
    total_valid = naukri_stats["valid_records"] + gig_stats["valid_records"] + cbnexus_stats["valid_records"]
    total_repaired = naukri_stats["repaired_records"] + gig_stats["repaired_records"] + cbnexus_stats["repaired_records"]
    total_rejected = naukri_stats["rejected_records"] + gig_stats["rejected_records"] + cbnexus_stats["rejected_records"]
    total_issues = len(all_issues)

    report_content = f"""# ConsultBae Data Quality Report

Generated automatically by `src/clean_data.py`.

---

## 1. Executive Summary & Pipeline Metrics

| Metric | Naukri Applicants | Gig Workers | CBNexus Contacts | Total Across All Sources |
| :--- | :---: | :---: | :---: | :---: |
| **Raw Input Records** | {naukri_stats['raw_records']} | {gig_stats['raw_records']} | {cbnexus_stats['raw_records']} | **{total_raw}** |
| **Valid & Cleaned Output** | {naukri_stats['valid_records']} | {gig_stats['valid_records']} | {cbnexus_stats['valid_records']} | **{total_valid}** |
| **Repaired Records** | {naukri_stats['repaired_records']} | {gig_stats['repaired_records']} | {cbnexus_stats['repaired_records']} | **{total_repaired}** |
| **Rejected Records** | {naukri_stats['rejected_records']} | {gig_stats['rejected_records']} | {cbnexus_stats['rejected_records']} | **{total_rejected}** |
| **Data Quality Issues Logged** | {naukri_stats['issues_detected']} | {gig_stats['issues_detected']} | {cbnexus_stats['issues_detected']} | **{total_issues}** |

---

## 2. Structural & Critical Data Quality Findings

### 2.1 Source 2 (Gig Workers) — Completely Blank Record
- **Location**: Line 12 in `source2_gig_workers.csv` (`row_index=12`).
- **Detection**: Checked for all `NaN` / empty string values across all 6 columns.
- **Action**: **REJECTED** (Excluded from `gig_workers_cleaned.csv`).

### 2.2 Source 2 (Gig Workers) — Shifted / Malformed Isha Chopra Record
- **Location**: Line 20 in `source2_gig_workers.csv`.
- **Raw Input**: `"react, javascript, mysql", ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG, Isha Chopra, 1406/hr, Pune, active`
- **Detection**: Recognized pattern where `email_id` contained skill keywords and `worker_name` contained `@` symbol.
- **Action**: **REPAIRED**. Fields were reconstructed into their intended columns:
  - `email_id` $\rightarrow$ `ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG`
  - `worker_name` $\rightarrow$ `Isha Chopra`
  - `rate` $\rightarrow$ `1406/hr`
  - `location` $\rightarrow$ `Pune`
  - `status` $\rightarrow$ `active`
  - `skill_tags` $\rightarrow$ `react, javascript, mysql`

### 2.3 Source 3 (CBNexus Contacts) — Duplicate Header Row
- **Location**: Line 16 in `source3_cbnexus_contacts.csv`.
- **Raw Input**: `Name,Phone Number,City,Verified,Projects Completed`
- **Detection**: Evaluated rows matching exact header column names.
- **Action**: **REJECTED** (Filtered out of `cbnexus_cleaned.csv`).

---

## 3. Field Normalization Summary

### 3.1 Current CTC Scale (Naukri Applicants)
- **Problem**: CTC values used mixed scales (e.g., `4.2`, `8.3` LPA vs `417964.0`, `332456.0` INR).
- **Resolution**: Ruleset multiplied values $< 100$ by $100,000$ to create a unified `current_ctc_inr` field (e.g., `4.2` $\rightarrow$ `420000.0`).

### 3.2 Gig Worker Rate Structuring
- **Problem**: Rates mixed hourly (`1415/hr`) and monthly k-notation (`15k/month`).
- **Resolution**: Parsed into distinct `rate_amount` and `rate_unit` columns without converting monthly to hourly rates arbitrarily (e.g., `15k/month` $\rightarrow$ `amount=15000.0`, `unit='monthly'`).

### 3.3 Phone Number Formatting
- **Problem**: Inconsistent formats (`+919000000254`, `09000000287`, `9000000237`, `+91-9000000131`).
- **Resolution**: Standardized into 10-digit national numbers while retaining original raw values.

### 3.4 Date Standardization
- **Problem**: Naukri dates mixed formats (`24-07-2026`, `2026-08-08`, `07/13/2026`, `7 Jul 2026`).
- **Resolution**: Converted all valid dates to ISO 8601 `YYYY-MM-DD`.

### 3.5 City Alias Resolution
- **Problem**: Mixed casing and city variations (`pune`/`PUNE`, `Gurgaon`/`GURGAON`/`gurugram`, `Bangalore`/`Bengaluru`).
- **Resolution**: Standardized casing and mapped aliases (`Gurgaon` $\rightarrow$ `Gurugram`, `Bangalore` $\rightarrow$ `Bengaluru`).

### 3.6 Verified Field Boolean Coercion
- **Problem**: CBNexus `Verified` column contained `Y`, `Yes`, `yes`, `N`, `No`.
- **Resolution**: Converted strings to true booleans (`true`/`false`).

---

## 4. Complete Issue Log ({total_issues} Detected Anomalies)

| Source | Row | Issue Type | Severity | Action Taken | Details |
| :--- | :---: | :--- | :---: | :---: | :--- |
"""
    for issue in all_issues[:50]: # First 50 issues detailed in table
        report_content += f"| {issue['source']} | {issue['row_index']} | {issue['issue_type']} | {issue['severity']} | {issue['action']} | {issue['details']} |\n"

    if len(all_issues) > 50:
        report_content += f"\n*... and {len(all_issues) - 50} additional minor formatting normalization issues logged during ingestion.*\n"

    report_path = DOCS_DIR / "DATA_QUALITY_REPORT.md"
    report_path.write_text(report_content, encoding="utf-8")
    print(f"Data Quality Report written to {report_path}")


def main():
    print("=" * 80)
    print("STARTING CONSULTBAE DATA CLEANING PIPELINE")
    print("=" * 80)

    naukri_df, naukri_issues, naukri_stats = process_naukri_applicants()
    gig_df, gig_issues, gig_stats = process_gig_workers()
    cbnexus_df, cbnexus_issues, cbnexus_stats = process_cbnexus_contacts()

    # Save cleaned files
    naukri_out = CLEANED_DIR / "naukri_cleaned.csv"
    gig_out = CLEANED_DIR / "gig_workers_cleaned.csv"
    cbnexus_out = CLEANED_DIR / "cbnexus_cleaned.csv"

    naukri_df.to_csv(naukri_out, index=False)
    gig_df.to_csv(gig_out, index=False)
    cbnexus_df.to_csv(cbnexus_out, index=False)

    print(f"[1/3] Saved cleaned Naukri data ({len(naukri_df)} rows) -> {naukri_out}")
    print(f"[2/3] Saved cleaned Gig Workers data ({len(gig_df)} rows) -> {gig_out}")
    print(f"[3/3] Saved cleaned CBNexus data ({len(cbnexus_df)} rows) -> {cbnexus_out}")

    all_issues = naukri_issues + gig_issues + cbnexus_issues
    generate_markdown_report(naukri_stats, gig_stats, cbnexus_stats, all_issues)

    print("\n" + "=" * 80)
    print("DATA CLEANING PIPELINE COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
