# Data Quality and Normalization Rules

This document defines the validation, cleaning, and normalization rules used across the three datasets (source1_naukri_applicants.csv, source2_gig_workers.csv, and source3_cbnexus_contacts.csv).

---

## 1. Structural Validation

- Blank Rows: Empty rows (where all fields are missing or whitespace) are detected and dropped before processing.
- Duplicate Headers: Extra header lines embedded inside the data are detected and removed.
- Malformed Rows: Rows where values shifted into the wrong columns (like skills appearing in the email column) are detected and repaired.
- Schema Verification: Column names and order are checked to ensure each file matches its expected layout.

---

## 2. Email Cleanup

- Trimming: Remove leading and trailing spaces.
- Casing: Convert all email addresses to lowercase (e.g. TANVI.SHARMA56@MAILTEST.EXAMPLE.ORG -> tanvi.sharma56@mailtest.example.org).
- Storage: Cleaned emails are used for matching while original raw strings are preserved in source logs.

---

## 3. Phone Number Cleanup

- Digit Extraction: Remove non-digit characters like spaces, dashes, plus signs, and country codes (+91 or 91).
- Standard Format: Store 10-digit national numbers (e.g. +91-9000000131 -> 9000000131).
- Raw Preservation: The original raw phone string is saved separately.

---

## 4. City Name Cleanup

- Formatting: Convert mixed casing to Title Case (e.g. pune -> Pune, GURGAON -> Gurugram).
- City Aliases: Map known old or colloquial city names to official city names:
  - Bangalore / bangalore -> Bengaluru
  - Gurgaon / GURGAON -> Gurugram
  - new delhi -> New Delhi
  - NOIDA -> Noida
- Raw Preservation: Keep original city text alongside the normalized city.

---

## 5. Status Cleanup

- Standard Casing: Convert all status strings to lowercase:
  - Active / active / ACTIVE -> active
  - Inactive / inactive -> inactive
  - Paused / paused -> paused

---

## 6. Verified Field Cleanup

- Boolean Conversion: Convert text truth values to boolean:
  - Y / Yes / yes / true -> true
  - N / No / no / false -> false

---

## 7. Date Standardization

- Supported Formats: Parse common date inputs like:
  - DD-MM-YYYY (e.g. 24-07-2026)
  - YYYY-MM-DD (e.g. 2026-08-08)
  - D MMM YYYY / DD MMM YYYY (e.g. 7 Jul 2026)
  - MM/DD/YYYY (e.g. 08/21/2026)
- Standard Output: Save all dates in standard ISO format (YYYY-MM-DD).

---

## 8. Current CTC Salary Cleanup

- Scale Detection: Identify whether salary is in LPA scale (e.g. 4.2, 8.3) or full annual INR (e.g. 417964).
- Rule:
  - If CTC is less than 100: Multiply by 100,000 to convert to full annual INR (e.g. 4.2 -> 420000.0).
  - If CTC is 100 or greater: Keep as full annual INR.
- Saved Field: current_ctc_inr

---

## 9. Gig Worker Rate Cleanup

- Format Extraction: Separate numeric rate amount and time period:
  - Hourly rates (e.g. 1415/hr) -> rate_amount = 1415, rate_unit = hourly
  - Monthly rates (e.g. 15k/month) -> parse 15k to 15000 -> rate_amount = 15000, rate_unit = monthly
- Unit Separation: Do not convert monthly rates to hourly rates without explicit business rules.

---

## 10. Skills Cleanup

- Parsing: Split comma-separated skills into clean tokens.
- Naming: Standardize casing for common tech skills (e.g. fastapi -> FastAPI, mongodb -> MongoDB, rest apis -> REST APIs, sql -> SQL, n8n -> n8n).
- Output: Store as clean, title-cased comma-separated strings ready for categorization.
