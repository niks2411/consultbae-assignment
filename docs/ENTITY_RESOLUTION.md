# Entity Resolution and Matching Specification

This document specifies the entity-resolution framework, scoring model, matching rules, decision matrix, conflict handling, and system architecture for unifying records across Naukri Applicants, Gig Workers, and CBNexus Contacts into single consolidated Person profiles.

---

## 1. Core Principles

1. Equal Weight for Primary Identifiers: Email (+40) and Phone (+40) carry equal weight as primary identity signals.
2. Supporting Attributes Cannot Merge Alone: Name (+10), City (+5), and Skills (+5) provide supporting evidence but cannot trigger an automatic merge without at least one primary identifier matching.
3. Hybrid Rule Engine: A 100-point confidence score works alongside strict decision rules to prevent invalid merges (e.g. separate individuals sharing the name "Arjun Mehta").
4. Preserve Conflicts: When two records merge but have conflicting values (like alternate emails or phones), both values are saved in conflict tracking tables rather than overwritten.

---

## 2. 100-Point Evidence Scoring Model

| Attribute | Matching Condition | Points |
| :--- | :--- | :---: |
| Email | Exact match on normalized email | +40 |
| Phone | Exact match on 10-digit phone | +40 |
| Name | Exact match or matching initials | +10 |
| City | Exact match on canonical city | +5 |
| Skills | At least 1 overlapping skill | +5 |
| Maximum Score | | 100 |

---

## 3. Confidence Categories

- 90–100 — High Confidence (Auto Merge): Full agreement on primary identifiers and supporting fields.
- 80–89 — Strong Match (Auto Merge): Both primary identifiers (Email and Phone) match (+80), even if secondary fields differ.
- 40–79 — Possible Match (Review / Flagged): Single primary identifier matches alongside supporting fields, or primary identifier conflict exists. System flags record pair for review.
- 0–39 — No Match (Separate Profiles): Insufficient evidence. Records remain separate individuals.

---

## 4. Hard Decision Rules

### Case 1: Email and Phone Both Match (80+ Points)
- Condition: Email matches AND Phone matches.
- Decision: Auto Merge (High Confidence).
- Example: `R. Verma` (rohit.verma13@mailtest.example.org, 9000000294) matches `Rohit Verma` (same email and phone).

### Case 2: Email Matches, Phone Conflicts (50–79 Points)
- Condition: Email matches, but Phone is different.
- Decision: Merge with Phone Conflict flag.
- Action: Merge profile under primary email, but record alternate phone in conflict log.

### Case 3: Phone Matches, Email Conflicts (50–79 Points)
- Condition: Phone matches, but Email is different.
- Decision: Merge with Email Conflict flag.
- Example: `Nikhil Chopra` in Naukri 1 (alt.nikhil.chopra70@example.com, 9000000103) vs Naukri 2 (nikhil.chopra70@example.com, 9000000103).
- Action: Merge profile under phone 9000000103, store alternate email in conflict log.

### Case 4: Same Name, Different Email and Phone (20 Points or Less)
- Condition: Name matches, but Email and Phone are completely different.
- Decision: Keep Separate.
- Reason: Shared names (e.g. multiple "Arjun Mehta" individuals) do not mean identity. Must remain distinct person records.

### Case 5: Same City and Skills Only (10 Points or Less)
- Condition: City and Skills match, but primary identifiers differ.
- Decision: Keep Separate.

### Case 6: Phone Matches, Email Missing (50–79 Points)
- Condition: Phone matches, Email is present in only one record.
- Decision: Merge profile.

### Case 7: Email Matches, Phone Missing (50–79 Points)
- Condition: Email matches, Phone is present in only one record.
- Decision: Merge profile.

### Case 8: Both Email and Phone Missing (20 Points or Less)
- Condition: Neither primary identifier is available.
- Decision: Keep Separate. Never merge based on name or city alone.

---

## 5. Decision Matrix

| Email | Phone | Name | Score Range | Decision | Flag |
| :--- | :--- | :--- | :---: | :--- | :--- |
| Same | Same | Same / Similar | 90–100 | Auto Merge | High Confidence Match |
| Same | Same | Different | 80–89 | Auto Merge | Strong Match Name Diff |
| Same | Different | Same / Similar | 50–79 | Review / Merge | Email Match Phone Conflict |
| Different | Same | Same / Similar | 50–79 | Review / Merge | Phone Match Email Conflict |
| Same | Missing | Same / Similar | 50–79 | Review / Merge | Email Match Phone Missing |
| Missing | Same | Same / Similar | 50–79 | Review / Merge | Phone Match Email Missing |
| Different | Different | Same | 10–20 | Keep Separate | Name Only Match |
| Different | Different | Different | 0–10 | Keep Separate | No Match |
| Missing | Missing | Same | 10–20 | Keep Separate | Insufficient Identity Data |

---

## 6. Conflict Tracking & Provenance

Every unified Person profile keeps a structured record of its source records and any identity conflicts:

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

For identity conflicts (e.g. Nikhil Chopra):

```json
{
  "person_id": "PER_026",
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

## 7. System Architecture & Pipeline Flow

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
          Score >= 80               40–79                     Score < 40
             │                         │                         │
             ▼                         ▼                         ▼
        AUTO MERGE             MERGE WITH FLAGS            KEEP SEPARATE
     (High Confidence)      (Phone/Email Conflict)          (No Match)
             │                         │                         │
             └─────────────────────────┼─────────────────────────┘
                                       ▼
                     Construct Consolidated Person Record
                      (With Source Provenance & Conflicts)
                                       │
                                       ▼
                     Persist to Unified PostgreSQL Database
```
