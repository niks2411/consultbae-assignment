# ConsultBae Data Quality Rules & Normalization Framework

This document outlines the formal validation, cleaning, and normalization rules applied across all ingested datasets (`source1_naukri_applicants.csv`, `source2_gig_workers.csv`, and `source3_cbnexus_contacts.csv`).

---

## 1. Structural Validation

- **Blank Records**: Completely empty rows (where all fields are `NaN` or whitespace) must be detected during validation and filtered out prior to downstream processing.
- **Header Duplication**: Ingested files containing repeated column header names as data rows must be detected and removed.
- **Malformed / Shifted Records**: Rows where values are misaligned across column boundaries (e.g., skill strings appearing in email or name columns) must be identified via schema validation rules and either repaired or flagged for manual recovery.
- **Column Schema Checks**: Ensure each source matches its expected column footprint. Unexpected missing or extra columns trigger structural validation alerts.

---

## 2. Email Normalization

- **Trimming**: Remove leading and trailing whitespace.
- **Casing**: Convert all email addresses to lowercase (e.g., `TANVI.SHARMA56@MAILTEST.EXAMPLE.ORG` $\rightarrow$ `tanvi.sharma56@mailtest.example.org`).
- **Matching & Storage**: Normalized emails serve as primary identity resolution keys. Raw original values are preserved where necessary for provenance.

---

## 3. Phone Normalization

- **Digit Extraction**: Strip non-numeric characters (hyphens, spaces, plus signs, country codes like `+91` or `91`).
- **Canonical Representation**: Standardize 10-digit national numbers (e.g., `+91-9000000131` $\rightarrow$ `9000000131`, `919000000254` $\rightarrow$ `9000000254`).
- **Validation**: Reject or flag numbers with invalid length ($<10$ or $>10$ digits after stripping country code).

---

## 4. City Normalization

- **Casing**: Standardize mixed casing to Title Case (e.g., `pune`, `PUNE` $\rightarrow$ `Pune`; `GURGAON`, `gurugram` $\rightarrow$ `Gurugram`).
- **Alias Resolution**: Map known city name variations to canonical naming conventions:
  - `Bangalore` / `bangalore` / `Bengaluru` $\rightarrow$ `Bengaluru`
  - `Gurgaon` / `GURGAON` / `gurugram` $\rightarrow$ `Gurugram`
  - `new delhi` / `NOIDA` $\rightarrow$ `New Delhi` / `Noida`
- **Raw Preservation**: Retain raw city strings alongside normalized city names to prevent loss of original source detail.

---

## 5. Status Normalization

- **Casing Standardization**: Map casing variations to lowercase canonical states:
  - `Active` / `active` / `ACTIVE` $\rightarrow$ `active`
  - `Inactive` / `inactive` / `INACTIVE` $\rightarrow$ `inactive`
  - `Paused` / `paused` $\rightarrow$ `paused`

---

## 6. Verified Field Normalization

- **Boolean Coercion**: Convert string representation of truth values to boolean:
  - `Y` / `Yes` / `yes` / `true` $\rightarrow$ `true`
  - `N` / `No` / `no` / `false` $\rightarrow$ `false`

---

## 7. Date Standardization

- **Supported Inputs**: Parse multiple date formats present in source datasets:
  - `DD-MM-YYYY` (e.g., `24-07-2026`)
  - `YYYY-MM-DD` (e.g., `2026-08-08`)
  - `D MMM YYYY` / `DD MMM YYYY` (e.g., `7 Jul 2026`, `22 Jul 2026`)
  - `MM/DD/YYYY` (e.g., `08/21/2026`)
- **Canonical Output**: Standardize all valid dates into ISO 8601 string format (`YYYY-MM-DD`).

---

## 8. Current CTC Normalization

- **Scale Detection**: Distinguish between Lakhs per annum (LPA) representation (e.g., `4.2`, `8.3`, `5.1`) and absolute annual INR figures (e.g., `417964.0`, `332456.0`).
- **Conversion Rule**:
  - Values $< 100$: Multiply by $100,000$ to compute canonical absolute annual CTC in INR (e.g., `4.2` $\rightarrow$ `420000.0`).
  - Values $\ge 100$: Retain directly as absolute annual CTC in INR (e.g., `417964.0`).
- **Canonical Output Field**: `current_ctc_inr`.

---

## 9. Gig Worker Rate Normalization

- **Format Parsing**: Extract numeric magnitude and rate unit separately:
  - Hourly rates (e.g., `1415/hr`, `403/hr`) $\rightarrow$ `rate_amount = 1415`, `rate_unit = "hourly"`
  - Monthly rates (e.g., `15k/month`, `73k/month`) $\rightarrow$ Parse `15k` to `15000` $\rightarrow$ `rate_amount = 15000`, `rate_unit = "monthly"`
- **Strict Unit Separation**: Do not arbitrarily convert monthly rates into hourly rates without an explicit business multiplier.

---

## 10. Skills Normalization

- **Parsing**: Split comma-separated skill lists into cleaned individual tokens.
- **Canonical Naming**: Standardize capitalization and naming across variations (e.g., `fastapi` $\rightarrow$ `FastAPI`, `mongodb` $\rightarrow$ `MongoDB`, `rest apis` $\rightarrow$ `REST APIs`, `sql` $\rightarrow$ `SQL`, `n8n` $\rightarrow$ `n8n`).
- **Format**: Output as clean, deduplicated, sorted list/comma-separated strings ready for LLM skill categorization.
