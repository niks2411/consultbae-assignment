"""
Unit Test Suite for Entity Resolution Matching Logic.
Verifies all 6 mandatory decision scenarios.
"""

import unittest
from entity_resolution import calculate_match_score


class TestEntityResolution(unittest.TestCase):

    def test_scenario1_full_match(self):
        """Scenario 1: same email, same phone, same name -> AUTO_MERGE (Score >= 80)."""
        r1 = {"email": "rohit@example.com", "phone": "9000000294", "name": "Rohit Verma", "city": "Bengaluru", "skills": "Python, SQL"}
        r2 = {"email": "rohit@example.com", "phone": "9000000294", "name": "Rohit Verma", "city": "Bengaluru", "skills": "Python, SQL"}
        score, decision, reasons, flags = calculate_match_score(r1, r2)
        self.assertGreaterEqual(score, 80)
        self.assertEqual(decision, "AUTO_MERGE")

    def test_scenario2_email_match_phone_conflict(self):
        """Scenario 2: same email, diff phone, same name -> AUTO_MERGE_WITH_FLAGS (PHONE_CONFLICT)."""
        r1 = {"email": "test@example.com", "phone": "9000000001", "name": "Test User", "city": "Pune", "skills": ""}
        r2 = {"email": "test@example.com", "phone": "9000000002", "name": "Test User", "city": "Pune", "skills": ""}
        score, decision, reasons, flags = calculate_match_score(r1, r2)
        self.assertEqual(decision, "AUTO_MERGE_WITH_FLAGS")
        self.assertIn("PHONE_CONFLICT", flags)

    def test_scenario3_phone_match_email_conflict(self):
        """Scenario 3: diff email, same phone, same name -> AUTO_MERGE_WITH_FLAGS (EMAIL_CONFLICT)."""
        r1 = {"email": "email1@example.com", "phone": "9000000103", "name": "Nikhil Chopra", "city": "Noida", "skills": ""}
        r2 = {"email": "email2@example.com", "phone": "9000000103", "name": "Nikhil Chopra", "city": "Noida", "skills": ""}
        score, decision, reasons, flags = calculate_match_score(r1, r2)
        self.assertEqual(decision, "AUTO_MERGE_WITH_FLAGS")
        self.assertIn("EMAIL_CONFLICT", flags)

    def test_scenario4_same_name_diff_contacts(self):
        """Scenario 4: diff email, diff phone, same name -> SEPARATE (NAME_ONLY_MATCH)."""
        r1 = {"email": "arjun1@example.com", "phone": "9000000131", "name": "Arjun Mehta", "city": "Noida", "skills": ""}
        r2 = {"email": "arjun2@example.com", "phone": "9000000272", "name": "Arjun Mehta", "city": "Noida", "skills": ""}
        score, decision, reasons, flags = calculate_match_score(r1, r2)
        self.assertEqual(decision, "SEPARATE")
        self.assertIn("NAME_ONLY_MATCH", flags)

    def test_scenario5_missing_contacts(self):
        """Scenario 5: same name, city, skills, missing email & phone -> SEPARATE (INSUFFICIENT_IDENTITY_DATA)."""
        r1 = {"email": "", "phone": "", "name": "Anonymous User", "city": "Pune", "skills": "Python"}
        r2 = {"email": "", "phone": "", "name": "Anonymous User", "city": "Pune", "skills": "Python"}
        score, decision, reasons, flags = calculate_match_score(r1, r2)
        self.assertEqual(decision, "SEPARATE")
        self.assertIn("INSUFFICIENT_IDENTITY_DATA", flags)

    def test_scenario6_same_contacts_diff_name(self):
        """Scenario 6: same email, diff name (initials), same phone -> AUTO_MERGE."""
        r1 = {"email": "rohit@example.com", "phone": "9000000294", "name": "R. Verma", "city": "Bengaluru", "skills": ""}
        r2 = {"email": "rohit@example.com", "phone": "9000000294", "name": "Rohit Verma", "city": "Bengaluru", "skills": ""}
        score, decision, reasons, flags = calculate_match_score(r1, r2)
        self.assertGreaterEqual(score, 80)
        self.assertEqual(decision, "AUTO_MERGE")


if __name__ == "__main__":
    unittest.main()
