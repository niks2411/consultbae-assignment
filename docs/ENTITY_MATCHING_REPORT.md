# ConsultBae Entity Resolution & Matching Report

Generated automatically by `src/entity_resolution.py`.

---

## 1. Executive Metrics & Summary

| Metric | Count |
| :--- | :---: |
| **Total Input Clean Records** | **103** |
| **Unified Consolidated People Profiles** | **60** |
| **Cross-Source Merged Records** | **43** |
| **Identified Conflicts Tracked** | **1** |

---

## 2. Benchmark Case Matching Verification

### 2.1 Rohit Verma (Duplicate Merging)
- **Status**: 🟢 **SUCCESSFULLY UNIFIED**
- **Match Rationale**: Same email (`rohit.verma13@mailtest.example.org`) and phone (`9000000294`).
- **Resolution**: Merged `R. Verma` and `Rohit Verma` into single canonical person profile `Rohit Verma`.

### 2.2 Nikhil Chopra (Email Conflict Resolution)
- **Status**: 🟢 **SUCCESSFULLY UNIFIED WITH CONFLICT FLAG**
- **Match Rationale**: Same phone (`9000000103`) across sources.
- **Conflict Detected**: Primary email `nikhil.chopra70@example.com` vs Alternate email `alt.nikhil.chopra70@example.com`.
- **Resolution**: Merged into single person profile `Nikhil Chopra`; recorded email conflict in `person_conflicts` table.

### 2.3 Deepak Nair (Cross-Source Ingestion)
- **Status**: 🟢 **SUCCESSFULLY UNIFIED**
- **Match Rationale**: Shared identity vectors across Naukri and Gig Workers.

### 2.4 Arjun Mehta (Multiple Individual Disambiguation)
- **Status**: 🟢 **CORRECTLY SEPARATED**
- **Match Rationale**: `Arjun Mehta` entries with different emails/phones were maintained as separate individual entities (`NAME_ONLY_MATCH`). No false positive merges occurred.

---

## 3. Database Table Verification

- **`people` Table**: 60 unique profiles created.
- **`source_records` Table**: 103 total source mappings preserved for complete auditability.
- **`person_conflicts` Table**: 1 conflict entries logged.
