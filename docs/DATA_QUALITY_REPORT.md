# ConsultBae Data Quality Report

Generated automatically by `src/clean_data.py`.

---

## 1. Executive Summary & Pipeline Metrics

| Metric | Naukri Applicants | Gig Workers | CBNexus Contacts | Total Across All Sources |
| :--- | :---: | :---: | :---: | :---: |
| **Raw Input Records** | 42 | 32 | 31 | **105** |
| **Valid & Cleaned Output** | 42 | 31 | 30 | **103** |
| **Repaired Records** | 0 | 1 | 0 | **1** |
| **Rejected Records** | 0 | 1 | 1 | **2** |
| **Data Quality Issues Logged** | 81 | 64 | 40 | **185** |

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
  - `email_id` $ightarrow$ `ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG`
  - `worker_name` $ightarrow$ `Isha Chopra`
  - `rate` $ightarrow$ `1406/hr`
  - `location` $ightarrow$ `Pune`
  - `status` $ightarrow$ `active`
  - `skill_tags` $ightarrow$ `react, javascript, mysql`

### 2.3 Source 3 (CBNexus Contacts) — Duplicate Header Row
- **Location**: Line 16 in `source3_cbnexus_contacts.csv`.
- **Raw Input**: `Name,Phone Number,City,Verified,Projects Completed`
- **Detection**: Evaluated rows matching exact header column names.
- **Action**: **REJECTED** (Filtered out of `cbnexus_cleaned.csv`).

---

## 3. Field Normalization Summary

### 3.1 Current CTC Scale (Naukri Applicants)
- **Problem**: CTC values used mixed scales (e.g., `4.2`, `8.3` LPA vs `417964.0`, `332456.0` INR).
- **Resolution**: Ruleset multiplied values $< 100$ by $100,000$ to create a unified `current_ctc_inr` field (e.g., `4.2` $ightarrow$ `420000.0`).

### 3.2 Gig Worker Rate Structuring
- **Problem**: Rates mixed hourly (`1415/hr`) and monthly k-notation (`15k/month`).
- **Resolution**: Parsed into distinct `rate_amount` and `rate_unit` columns without converting monthly to hourly rates arbitrarily (e.g., `15k/month` $ightarrow$ `amount=15000.0`, `unit='monthly'`).

### 3.3 Phone Number Formatting
- **Problem**: Inconsistent formats (`+919000000254`, `09000000287`, `9000000237`, `+91-9000000131`).
- **Resolution**: Standardized into 10-digit national numbers while retaining original raw values.

### 3.4 Date Standardization
- **Problem**: Naukri dates mixed formats (`24-07-2026`, `2026-08-08`, `07/13/2026`, `7 Jul 2026`).
- **Resolution**: Converted all valid dates to ISO 8601 `YYYY-MM-DD`.

### 3.5 City Alias Resolution
- **Problem**: Mixed casing and city variations (`pune`/`PUNE`, `Gurgaon`/`GURGAON`/`gurugram`, `Bangalore`/`Bengaluru`).
- **Resolution**: Standardized casing and mapped aliases (`Gurgaon` $ightarrow$ `Gurugram`, `Bangalore` $ightarrow$ `Bengaluru`).

### 3.6 Verified Field Boolean Coercion
- **Problem**: CBNexus `Verified` column contained `Y`, `Yes`, `yes`, `N`, `No`.
- **Resolution**: Converted strings to true booleans (`true`/`false`).

---

## 4. Complete Issue Log (185 Detected Anomalies)

| Source | Row | Issue Type | Severity | Action Taken | Details |
| :--- | :---: | :--- | :---: | :---: | :--- |
| Naukri Applicants | 2 | Phone Format (Country Code Prefix) | LOW | NORMALIZE | Phone contains 91 prefix: '919000000254' |
| Naukri Applicants | 3 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'GURGAON' |
| Naukri Applicants | 4 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'GURGAON' |
| Naukri Applicants | 5 | Date Format (Text Month) | LOW | NORMALIZE | Date formatted with text month: '7 Jul 2026' |
| Naukri Applicants | 5 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'GURGAON' |
| Naukri Applicants | 6 | Phone Format (Country Code Prefix) | LOW | NORMALIZE | Phone contains 91 prefix: '919000000288' |
| Naukri Applicants | 6 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (4.2), needs conversion to absolute INR. |
| Naukri Applicants | 6 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'pune' |
| Naukri Applicants | 7 | Phone Format (Country Code Prefix) | LOW | NORMALIZE | Phone contains 91 prefix: '919000000143' |
| Naukri Applicants | 7 | Date Format (MM/DD/YYYY) | LOW | NORMALIZE | Date formatted with slashes: '07/13/2026' |
| Naukri Applicants | 8 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (8.3), needs conversion to absolute INR. |
| Naukri Applicants | 8 | Date Format (Text Month) | LOW | NORMALIZE | Date formatted with text month: '19 Jul 2026' |
| Naukri Applicants | 8 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'NOIDA' |
| Naukri Applicants | 9 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'PUNE' |
| Naukri Applicants | 10 | Phone Format (Country Code Prefix) | LOW | NORMALIZE | Phone contains 91 prefix: '919000000222' |
| Naukri Applicants | 10 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'gurugram ' |
| Naukri Applicants | 12 | Date Format (MM/DD/YYYY) | LOW | NORMALIZE | Date formatted with slashes: '07/03/2026' |
| Naukri Applicants | 12 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'new delhi' |
| Naukri Applicants | 13 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'Noida ' |
| Naukri Applicants | 14 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (5.1), needs conversion to absolute INR. |
| Naukri Applicants | 15 | Phone Format (Country Code Prefix) | LOW | NORMALIZE | Phone contains 91 prefix: '919000000211' |
| Naukri Applicants | 15 | Date Format (Text Month) | LOW | NORMALIZE | Date formatted with text month: '8 Jul 2026' |
| Naukri Applicants | 15 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'Noida ' |
| Naukri Applicants | 16 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (6.1), needs conversion to absolute INR. |
| Naukri Applicants | 16 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'Noida ' |
| Naukri Applicants | 17 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (5.8), needs conversion to absolute INR. |
| Naukri Applicants | 18 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (11.2), needs conversion to absolute INR. |
| Naukri Applicants | 18 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'Delhi NCR' |
| Naukri Applicants | 19 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (7.6), needs conversion to absolute INR. |
| Naukri Applicants | 19 | Date Format (MM/DD/YYYY) | LOW | NORMALIZE | Date formatted with slashes: '08/19/2026' |
| Naukri Applicants | 20 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'NOIDA' |
| Naukri Applicants | 21 | Phone Format (Country Code Prefix) | LOW | NORMALIZE | Phone contains 91 prefix: '919000000177' |
| Naukri Applicants | 21 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (2.4), needs conversion to absolute INR. |
| Naukri Applicants | 21 | Date Format (Text Month) | LOW | NORMALIZE | Date formatted with text month: '2 Jul 2026' |
| Naukri Applicants | 22 | Phone Format (Country Code Prefix) | LOW | NORMALIZE | Phone contains 91 prefix: '919000000162' |
| Naukri Applicants | 22 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (10.0), needs conversion to absolute INR. |
| Naukri Applicants | 22 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'pune' |
| Naukri Applicants | 23 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'NOIDA' |
| Naukri Applicants | 24 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (11.9), needs conversion to absolute INR. |
| Naukri Applicants | 25 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (6.1), needs conversion to absolute INR. |
| Naukri Applicants | 25 | Date Format (MM/DD/YYYY) | LOW | NORMALIZE | Date formatted with slashes: '08/13/2026' |
| Naukri Applicants | 26 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'pune' |
| Naukri Applicants | 27 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (7.8), needs conversion to absolute INR. |
| Naukri Applicants | 27 | Date Format (MM/DD/YYYY) | LOW | NORMALIZE | Date formatted with slashes: '07/03/2026' |
| Naukri Applicants | 27 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'NOIDA' |
| Naukri Applicants | 28 | Phone Format (Country Code Prefix) | LOW | NORMALIZE | Phone contains 91 prefix: '919000000231' |
| Naukri Applicants | 28 | Current CTC Scale (LPA Unit) | MEDIUM | NORMALIZE | CTC is represented in LPA scale (6.6), needs conversion to absolute INR. |
| Naukri Applicants | 28 | Date Format (MM/DD/YYYY) | LOW | NORMALIZE | Date formatted with slashes: '08/16/2026' |
| Naukri Applicants | 29 | Date Format (Text Month) | LOW | NORMALIZE | Date formatted with text month: '5 Jul 2026' |
| Naukri Applicants | 29 | City Casing / Whitespace | LOW | NORMALIZE | City has irregular casing/whitespace: 'gurugram ' |

*... and 135 additional minor formatting normalization issues logged during ingestion.*
