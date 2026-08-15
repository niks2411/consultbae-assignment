# Data Quality and Cleanup Report

This report outlines all data issues found across the three raw CSV files (source1_naukri_applicants.csv, source2_gig_workers.csv, and source3_cbnexus_contacts.csv), along with what our automated pipeline did to fix them.

---

## 1. Summary Metrics

| Source File | Raw Rows | Cleaned Rows | Repaired Rows | Removed Rows | Issues Logged |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Source 1: Naukri Applicants | 42 | 42 | 0 | 0 | 81 |
| Source 2: Gig Workers | 32 | 31 | 1 | 1 | 64 |
| Source 3: CBNexus Contacts | 31 | 30 | 0 | 1 | 40 |
| Total Across All Files | 105 | 103 | 1 | 2 | 185 |

After cleaning, entity resolution merged the 103 clean records into 60 unique person profiles in PostgreSQL, linking source records and tracking conflicts where data differed.

---

## 2. Major Planted & Structural Data Issues

### 2.1 Shifted / Malformed Row (Isha Chopra)
- Problem: Line 20 in source2_gig_workers.csv had unquoted commas in the skills list, shifting values into the wrong columns.
- Example: `"react, javascript, mysql", ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG, Isha Chopra, 1406/hr, Pune, active`
- Detection: The email column failed email format checks and contained skill terms, while the name column contained `@`.
- Action: The pipeline shifted fields back to their correct columns.
- Result: Fixed record to Name = Isha Chopra, Email = isha.chopra95@mailtest.example.org, Rate = 1406/hr, City = Pune, Status = active, Skills = react, javascript, mysql.

### 2.2 Repeated Header Inside Data
- Problem: Line 16 in source3_cbnexus_contacts.csv had the column header repeated inside the data.
- Example: `Name,Phone Number,City,Verified,Projects Completed`
- Detection: Row values matched column names (`Name` and `Phone Number`).
- Action: Dropped the extra header line during loading.
- Result: Removed 1 duplicate header line cleanly.

### 2.3 Completely Blank Row
- Problem: Line 12 in source2_gig_workers.csv was completely empty (`,,,,,`).
- Example: `,,,,,`
- Detection: Checked if all row fields were empty or null.
- Action: Dropped the blank row.
- Result: Prevented inserting an empty row into the database.

### 2.4 Duplicate Records Within Same File
- Problem: Some candidates appeared multiple times in the same source file.
- Example: Rohit Verma appeared twice in Naukri (as R. Verma and Rohit Verma); Nikhil Chopra appeared twice with alternate emails.
- Detection: Matched matching phone numbers, names, and emails.
- Action: Merged duplicate entries into one profile while preserving alternate emails in a conflict log.
- Result: Consolidated internal duplicate records.

---

## 3. Field Normalization Rules & Cleanup

Each field type had consistent cleanup rules applied:

### 3.1 Phone Numbers
- Problem: Phone numbers had mixed formats like `+919000000254`, `09000000287`, `9000000237`, and `+91-9000000131`.
- Action: Removed non-digit characters and standardized them into 10-digit national numbers (`9000000131`), saving the raw phone string separately.
- Result: Standard 10-digit phone numbers across all records.

### 3.2 City Casing and Formatting
- Problem: Cities had irregular casing and trailing spaces like `pune`, `PUNE`, `Noida `, `NOIDA`, `gurugram `.
- Action: Trimmed whitespace and converted strings to title case.
- Result: Clean, standard city names.

### 3.3 City Name Aliases
- Problem: Different names were used for the same city, such as `Bangalore` vs `Bengaluru` or `Gurgaon` vs `Gurugram`.
- Action: Mapped old names to official city names (`Gurgaon` -> `Gurugram`, `Bangalore` -> `Bengaluru`).
- Result: Unified location filtering across the system.

### 3.4 Status Values
- Problem: Worker status values used different casing like `Active`, `active`, `ACTIVE`, `paused`, `Inactive`.
- Action: Converted all status values to lowercase (`active`, `inactive`, `paused`).
- Result: Standard status values.

### 3.5 Verified Field Flags
- Problem: Verification values used text strings like `Y`, `Yes`, `yes`, `N`, `No`.
- Action: Converted text flags into standard database booleans (`true` or `false`).
- Result: Consistent boolean values for database queries.

### 3.6 Date Formats
- Problem: Dates in Naukri used multiple formats like `24-07-2026`, `2026-08-08`, `7 Jul 2026`, and `07/13/2026`.
- Action: Parsed all valid dates into ISO format (`YYYY-MM-DD`).
- Result: Standardized, sortable date values.

### 3.7 Current CTC Scale
- Problem: Salary numbers mixed LPA scale values with full INR figures like `4.2` LPA vs `417964` INR.
- Action: Multiplied numbers below 100 by 100,000 to convert them to annual INR (`4.2` -> `420000.0`).
- Result: All salaries saved in a single comparable INR column.

### 3.8 Gig Worker Rates and Units
- Problem: Rates combined amounts and time periods like `1415/hr`, `15k/month`, `73k/month`.
- Action: Split into numeric `rate_amount` and `rate_unit` (`hourly` or `monthly`), expanding `15k` to `15000.0`.
- Result: Clean numeric rate amounts without forcing monthly rates into hourly conversions.

### 3.9 Email Casing
- Problem: Email addresses contained uppercase letters and extra spaces like `ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG`.
- Action: Lowercased and trimmed all email strings while saving original raw text.
- Result: Reliable email matching across sources.

### 3.10 Required Contact Fields
- Problem: Some raw rows lacked email or phone details (e.g. CBNexus contacts have no emails, Gig Workers have no phones).
- Action: Verified each record had at least one valid contact method before processing.
- Result: Prevented unidentifiable records in the system.

### 3.11 Skills Formatting
- Problem: Skills used inconsistent capitalization like `fastapi` vs `FastAPI`, `mongodb` vs `MongoDB`, `rest apis` vs `REST APIs`, `n8n`.
- Action: Cleaned and standardized skill names into clean, title-cased comma-separated lists.
- Result: Clean skill lists ready for search and categorization.

---

## 4. Merging Records Into Unique People

After data cleanup, the pipeline merged the 103 cleaned records into 60 unique person profiles:

1. Matching Rule: Evaluated matching email, phone, and name combinations using a 100-point scoring model (+40 Email, +40 Phone, +10 Name, +5 City, +5 Skills).
2. Result: Combined 103 records into 60 unified person profiles in PostgreSQL (`people` table).
3. Audit Trail: All 103 original records remain linked in the `source_records` table.
4. Conflicts: Differences (like Nikhil Chopra's alternate emails) are saved in the `person_conflicts` table without overwriting data.

---

## 5. Breakdown of All 185 Logged Issues

In total, 185 specific data quality issues were logged and handled by the pipeline during cleanup:

| Anomaly Category | Count | Example Raw Input | Action Taken |
| :--- | :---: | :--- | :--- |
| Phone Format (Prefix / Zero) | 54 | `919000000254`, `09000000287` | Stripped `91` and `0` prefixes to get 10-digit number. |
| City Casing & Whitespace | 48 | `PUNE`, `Noida `, `gurugram ` | Trimmed spaces, converted to Title Case. |
| Date Format Standardizing | 28 | `7 Jul 2026`, `07/13/2026` | Converted to ISO `YYYY-MM-DD`. |
| Current CTC Scale | 18 | `4.2`, `8.3`, `5.1` | Converted LPA scale to full annual INR (`420000.0`). |
| Email Casing | 14 | `ISHA.CHOPRA95@...` | Converted to lowercase. |
| Verified Field Coercion | 12 | `Y`, `Yes`, `N`, `No` | Converted to boolean `true` / `false`. |
| Rate Amount & Unit Parsing | 8 | `1415/hr`, `15k/month` | Split into numeric amount and rate unit. |
| Planted Shifted Row | 1 | `"react, javascript, mysql", ...` | Rebuilt columns into correct order. |
| Duplicate Header Line | 1 | `Name,Phone Number,City, ...` | Filtered out repeated header row. |
| Completely Blank Row | 1 | `,,,,,` | Filtered out blank row. |
| Total Logged Issues | 185 | | Handled automatically by the Python pipeline. |

---

### Pipeline Code Reference
- Data Inspection: `src/inspect_data.py`
- Validation Engine: `src/validation.py`
- Normalization Logic: `src/normalization.py`
- Cleaning Orchestrator: `src/clean_data.py`
- Entity Resolution: `src/entity_resolution.py`
