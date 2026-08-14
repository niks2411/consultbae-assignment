# ConsultBae Entity Resolution & Identity Matching Specification

This document specifies the official entity-resolution framework, confidence scoring model, hard matching rules, decision matrix, conflict flagging mechanisms, and architecture for unifying records across Naukri Applicants, Gig Workers, and CBNexus Contacts into single consolidated Person profiles.

---

## 1. Core Philosophy & Principles

1. **Equal Weight for Primary Identifiers**: Normalized Email (+40) and Normalized Phone (+40) carry equal weight as primary deterministic identity signals.
2. **Supporting Attributes Cannot Establish Identity Alone**: Name (+10), City (+5), and Skills (+5) provide supporting evidence but can never trigger an automatic merge without at least one primary identifier matching.
3. **Deterministic + Rule-Based Hybrid**: A 100-point confidence score is evaluated alongside strict deterministic decision rules to prevent erroneous fuzzy merges (e.g. two distinct individuals sharing the name "Arjun Mehta").
4. **Preserve Conflicts, Never Overwrite**: When two records merge based on high confidence but contain conflicting secondary attributes (such as alternate emails or phones), both values are preserved in structured array fields (`alternate_emails`, `alternate_phones`, `conflict_flags`).

---

## 2. 100-Point Evidence Scoring Model

| Attribute | Matching Condition | Weight / Points |
| :--- | :--- | :---: |
| **Normalized Email** | Exact match on `email_normalized` | **+40** |
| **Normalized Phone** | Exact match on 10-digit `phone_normalized` | **+40** |
| **Normalized Name** | Exact match or verified initials/abbreviation | **+10** |
| **Normalized City** | Exact match on canonical city name | **+5** |
| **Overlapping Skills** | $\ge 1$ common skill in normalized list | **+5** |
| **Maximum Score** | | **100** |

---

## 3. Confidence Level Classifications

- **🟢 90–100 — HIGH CONFIDENCE (AUTO MERGE)**: Full agreement on primary identifiers and supporting attributes. High-certainty automatic merge.
- **🟢 80–89 — STRONG MATCH (AUTO MERGE)**: Both primary identifiers (Email + Phone) match exactly (+80), even if secondary attributes differ. Automatic merge.
- **🟡 40–79 — POSSIBLE MATCH (REVIEW / MANUAL FLAG)**: Single primary identifier matches alongside supporting attributes, OR primary identifier conflict exists. System flags record pair for review rather than silent auto-merging.
- **🔴 0–39 — NO MATCH (SEPARATE INDIVIDUALS)**: Insufficient evidence. Records are maintained as separate individual entities in the unified database.

---

## 4. Hard Matching & Decision Rules

### Case 1: Email + Phone Both Match ($\ge 80$ Points)
- **Condition**: `Email` matches AND `Phone` matches.
- **Decision**: 🟢 **AUTO MERGE** (`HIGH_CONFIDENCE_MATCH` / `STRONG_MATCH`).
- **Example**: `R. Verma` (email: `rohit.verma13@mailtest.example.org`, phone: `9000000294`) matches `Rohit Verma` (same email and phone).

### Case 2: Email Matches, Phone Differs / Conflict (50–79 Points)
- **Condition**: `Email` matches, but `Phone` is different.
- **Decision**: 🟡 **REVIEW / CONDITIONAL MERGE** (`EMAIL_MATCH_PHONE_CONFLICT`).
- **Action**: Merge identity under primary email, but record alternate phone in `alternate_phones` array and flag `PHONE_CONFLICT`.

### Case 3: Phone Matches, Email Differs / Conflict (50–79 Points)
- **Condition**: `Phone` matches, but `Email` is different.
- **Decision**: 🟡 **REVIEW / CONDITIONAL MERGE** (`PHONE_MATCH_EMAIL_CONFLICT`).
- **Example**: `Nikhil Chopra` in Naukri 1 (`alt.nikhil.chopra70@example.com`, phone `09000000103`) vs Naukri 2 (`nikhil.chopra70@example.com`, phone `09000000103`).
- **Action**: Merge identity under primary phone `9000000103`, store alternate email in `alternate_emails`, and flag `EMAIL_CONFLICT`.

### Case 4: Same Name + Different Email + Different Phone ($\le 20$ Points)
- **Condition**: Name matches, but Email AND Phone are completely different.
- **Decision**: 🔴 **SEPARATE INDIVIDUALS** (`NAME_ONLY_MATCH`).
- **Reason**: Shared names (e.g. multiple "Arjun Mehta" individuals) do not imply identity. Must remain distinct person records.

### Case 5: Same City + Similar Skills Only ($\le 10$ Points)
- **Condition**: City and Skills match, but primary identifiers differ or are missing.
- **Decision**: 🔴 **SEPARATE INDIVIDUALS** (`NO_MATCH`).

### Case 6: Phone Matches, Email Missing (50–79 Points)
- **Condition**: Phone matches, Email is present in only one record.
- **Decision**: 🟡 **REVIEW / MERGE** (`PHONE_MATCH_EMAIL_MISSING`).

### Case 7: Email Matches, Phone Missing (50–79 Points)
- **Condition**: Email matches, Phone is present in only one record.
- **Decision**: 🟡 **REVIEW / MERGE** (`EMAIL_MATCH_PHONE_MISSING`).

### Case 8: Both Email & Phone Missing ($\le 20$ Points)
- **Condition**: Neither primary identifier is available.
- **Decision**: 🔴 **SEPARATE INDIVIDUALS** (`INSUFFICIENT_IDENTITY_DATA`). Never merge based on name/city alone.

---

## 5. Comprehensive Decision Matrix

| Normalized Email | Normalized Phone | Normalized Name | Score Range | Final Decision | Flag / Category |
| :--- | :--- | :--- | :---: | :--- | :--- |
| Same | Same | Same / Similar | 90–100 | 🟢 **AUTO MERGE** | `HIGH_CONFIDENCE_MATCH` |
| Same | Same | Different | 80–89 | 🟢 **AUTO MERGE** | `STRONG_MATCH_NAME_DIFF` |
| Same | Different | Same / Similar | 50–79 | 🟡 **REVIEW / MERGE** | `EMAIL_MATCH_PHONE_CONFLICT` |
| Different | Same | Same / Similar | 50–79 | 🟡 **REVIEW / MERGE** | `PHONE_MATCH_EMAIL_CONFLICT` |
| Same | Missing | Same / Similar | 50–79 | 🟡 **REVIEW / MERGE** | `EMAIL_MATCH_PHONE_MISSING` |
| Missing | Same | Same / Similar | 50–79 | 🟡 **REVIEW / MERGE** | `PHONE_MATCH_EMAIL_MISSING` |
| Different | Different | Same | 10–20 | 🔴 **SEPARATE** | `NAME_ONLY_MATCH` |
| Different | Different | Different | 0–10 | 🔴 **SEPARATE** | `NO_MATCH` |
| Missing | Missing | Same | 10–20 | 🔴 **SEPARATE** | `INSUFFICIENT_IDENTITY_DATA` |

---

## 6. Conflict Flagging & Provenance Preservation

Every consolidated Person profile maintains a structured record of its source records, match rationale, confidence score, and identity conflicts:

```json
{
  "person_id": "PER_001",
  "canonical_name": "Rohit Verma",
  "canonical_email": "rohit.verma13@mailtest.example.org",
  "canonical_phone": "9000000294",
  "match_confidence": 90,
  "match_level": "HIGH_CONFIDENCE",
  "match_reason": ["EXACT_EMAIL_MATCH", "EXACT_PHONE_MATCH", "NAME_INITIALS_MATCH"],
  "conflict_flags": [],
  "alternate_emails": [],
  "alternate_phones": [],
  "source_records": [
    {"source": "Naukri Applicants", "source_id": "NAUKRI_025", "name_used": "R. Verma"},
    {"source": "Naukri Applicants", "source_id": "NAUKRI_031", "name_used": "Rohit Verma"}
  ]
}
```

For identity conflict cases (e.g. Nikhil Chopra):

```json
{
  "person_id": "PER_027",
  "canonical_name": "Nikhil Chopra",
  "canonical_email": "nikhil.chopra70@example.com",
  "canonical_phone": "9000000103",
  "match_confidence": 75,
  "match_level": "POSSIBLE_MATCH",
  "match_reason": ["EXACT_PHONE_MATCH", "EXACT_NAME_MATCH"],
  "conflict_flags": ["EMAIL_CONFLICT"],
  "alternate_emails": ["alt.nikhil.chopra70@example.com"],
  "alternate_phones": [],
  "source_records": [
    {"source": "Naukri Applicants", "source_id": "NAUKRI_027", "email": "alt.nikhil.chopra70@example.com"},
    {"source": "Naukri Applicants", "source_id": "NAUKRI_037", "email": "nikhil.chopra70@example.com"}
  ]
}
```

---

## 7. Resolution Architecture & Pipeline Flow

```text
               3 Cleaned CSV Datasets (Naukri, Gig Workers, CBNexus)
                                       │
                                       ▼
                       Extract Identity Feature Vector
                    (email_norm, phone_norm, name_norm, city_norm, skills_list)
                                       │
                                       ▼
                    Pairwise Candidate Feature Comparison
                                       │
                                       ▼
                     Calculate 100-Point Evidence Score
                         (Email +40, Phone +40, Name +10, City +5, Skills +5)
                                       │
                                       ▼
                         Apply Hard Decision Matrix Rules
                                       │
             ┌─────────────────────────┼─────────────────────────┐
             ▼                         ▼                         ▼
          Score ≥80                 40–79                      Score <40
             │                         │                         │
             ▼                         ▼                         ▼
      🟢 AUTO MERGE           🟡 MERGE WITH FLAGS          🔴 KEEP SEPARATE
   (HIGH/STRONG MATCH)     (PHONE/EMAIL CONFLICT)            (NO MATCH)
             │                         │                         │
             └─────────────────────────┼─────────────────────────┘
                                       ▼
                     Construct Consolidated Person Record
                      (With Source Provenance & Conflicts)
                                       │
                                       ▼
                     Persist to Unified PostgreSQL Database
```
