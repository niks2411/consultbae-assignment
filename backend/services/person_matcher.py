import re
import psycopg2
from psycopg2.extras import RealDictCursor
from config import Config

def normalize_phone(phone: str) -> str:
    """Strips non-digit characters for robust phone matching."""
    if not phone:
        return ""
    return re.sub(r'\D', '', phone)

def match_person_by_phone_or_name(phone: str, name: str) -> str | None:
    """
    Attempts to match submitted phone or name against existing Task 1 `people` table.
    Returns person_id if match found, else None.
    """
    db_url = Config.DATABASE_URL
    if not db_url:
        return None

    norm_phone = normalize_phone(phone)

    try:
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # 1. Primary Phone match
        if norm_phone and len(norm_phone) >= 7:
            # Match last 10 digits or exact substring
            cursor.execute(r"""
                SELECT person_id, primary_phone 
                FROM people 
                WHERE REGEXP_REPLACE(primary_phone, '\D', '', 'g') LIKE %s
                   OR REGEXP_REPLACE(primary_phone, '\D', '', 'g') = %s
                LIMIT 1
            """, (f"%{norm_phone[-10:]}", norm_phone))
            result = cursor.fetchone()
            if result:
                cursor.close()
                conn.close()
                return result["person_id"]

        # 2. Canonical Name match (case-insensitive)
        if name and name.strip():
            cursor.execute("""
                SELECT person_id 
                FROM people 
                WHERE LOWER(canonical_name) = LOWER(%s)
                LIMIT 1
            """, (name.strip(),))
            result = cursor.fetchone()
            if result:
                cursor.close()
                conn.close()
                return result["person_id"]

        cursor.close()
        conn.close()
    except Exception as e:
        print(f"[PersonMatcher] Database query warning: {e}")
        return None

    return None
