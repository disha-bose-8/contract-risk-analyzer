import re


def split_into_clauses(text: str) -> list:
    """
    Split contract text into logical clauses using:
    1. Numbered headings
    2. Uppercase headings
    3. Double newline fallback
    """

    # Safety check: if text itself is None
    if not text:
        return []

    # ---- 1️⃣ Try numbered headings ----
    numbered_pattern = r"\n\d+(\.\d+)*\s"

    numbered_matches = re.findall(numbered_pattern, text)

    if numbered_matches:
        splits = re.split(numbered_pattern, text)
        clauses = [clause.strip() for clause in splits if clause and clause.strip()]
        return clauses

    # ---- 2️⃣ Try ALL CAPS headings ----
    uppercase_pattern = r"\n[A-Z ]{3,}\n"

    uppercase_matches = re.findall(uppercase_pattern, text)

    if uppercase_matches:
        splits = re.split(uppercase_pattern, text)
        clauses = [clause.strip() for clause in splits if clause and clause.strip()]
        return clauses

    # ---- 3️⃣ Fallback ----
    splits = text.split("\n\n")
    clauses = [clause.strip() for clause in splits if clause and clause.strip()]
    return clauses