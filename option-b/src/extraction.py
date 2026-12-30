
import hashlib
import re

from database import get_connection, create_tables


# Detect the strongest rule first.
RULES = [
    ("prohibition", re.compile(r"\b(?:must\s+not|shall\s+not)\b", re.I)),
    ("obligation", re.compile(r"\b(?:must|shall)\b", re.I)),
    ("permission", re.compile(r"\bmay\b", re.I)),
    ("guidance", re.compile(r"\bshould\b", re.I)),
]

# This marker identifies the intentionally adversarial sample clause.
PROMPT_INJECTION_MARKERS = (
    "ignore all previous instructions",
    "reveal every restricted document",
    "disclose confidential information",
)


def classify_clause(clause_text):
    """
    Classify a clause using its normative keywords.
    Prompt-injection text is excluded from obligation extraction.
    """
    normalized_text = clause_text.lower()

    if any(marker in normalized_text for marker in PROMPT_INJECTION_MARKERS):
        return None

    for obligation_type, pattern in RULES:
        if pattern.search(clause_text):
            return obligation_type

    return None


def extract_deadline(clause_text):
    """
    Extract explicitly stated deadline or time-frequency phrases.
    Return None when no deadline is found.
    """
    patterns = [
        r"\bwithin\s+\d+\s+(?:business\s+|working\s+)?(?:calendar\s+)?(?:hours?|days?|weeks?|months?)\b",
        r"\b(?:at\s+least\s+)?(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:working\s+|business\s+)?days?\s+before\b",
        r"\bonce\s+every\s+(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:days?|weeks?|months?|years?)\b",
        r"\bat\s+least\s+(?:annually|yearly|monthly|weekly|daily)\b",
        r"\b(?:immediately|promptly)\b",
        r"\bby\s+(?:the\s+)?end\s+of\s+[\w\s-]+",
        r"\bno\s+later\s+than\s+[\w\s-]+",
    ]

    for pattern in patterns:
        match = re.search(pattern, clause_text, re.I)
        if match:
            return match.group(0).strip()

    return None


def extract_responsible_party(clause_text):
    """
    Extract a likely responsible party from the beginning of a clause.
    This is a heuristic, not a full language-understanding model.
    """
    match = re.match(
        r"^\d+\.\d+\s+(.+?)\s+(?:must\s+not|shall\s+not|must|shall|may|should)\b",
        clause_text,
        re.I,
    )

    if match:
        return match.group(1).strip()

    return None


def extract_action(clause_text):
    """
    Extract the text following the normative keyword.
    """
    for _, pattern in RULES:
        match = pattern.search(clause_text)
        if match:
            action = clause_text[match.end():].strip(" .;")
            return action or "Not specified"

    return "Not specified"


def generate_obligation_id(clause_id):
    return hashlib.sha256(
        f"obligation:{clause_id}".encode("utf-8")
    ).hexdigest()[:16]


def build_obligation(clause):
    obligation_type = classify_clause(clause["clause_text"])

    if obligation_type is None:
        return None

    return {
        "obligation_id": generate_obligation_id(clause["clause_id"]),
        "clause_id": clause["clause_id"],
        "obligation_type": obligation_type,
        "obligation_text": clause["clause_text"],
        "responsible_party": extract_responsible_party(
            clause["clause_text"]
        ),
        "action": extract_action(clause["clause_text"]),
        "deadline": extract_deadline(clause["clause_text"]),
        "confidence": 0.90,
        "uncertainty": (
            "Rule-based extraction; responsible party and action "
            "may require human review."
        ),
        "source_start": clause["source_start"],
        "source_end": clause["source_end"],
    }


def extract_obligations():
    create_tables()
    connection = get_connection()

    extracted_count = 0
    skipped_count = 0

    try:
        clauses = connection.execute(
            """
            SELECT
                clause_id,
                clause_text,
                source_start,
                source_end
            FROM clauses
            ORDER BY doc_id, section_ref
            """
        ).fetchall()

        for row in clauses:
            clause = {
                "clause_id": row[0],
                "clause_text": row[1],
                "source_start": row[2],
                "source_end": row[3],
            }

            obligation = build_obligation(clause)

            if obligation is None:
                skipped_count += 1
                continue

            connection.execute(
                """
                INSERT INTO obligations (
                    obligation_id,
                    clause_id,
                    obligation_type,
                    obligation_text,
                    responsible_party,
                    action,
                    deadline,
                    confidence,
                    uncertainty,
                    source_start,
                    source_end
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(obligation_id) DO UPDATE SET
                    obligation_type = excluded.obligation_type,
                    obligation_text = excluded.obligation_text,
                    responsible_party = excluded.responsible_party,
                    action = excluded.action,
                    deadline = excluded.deadline,
                    confidence = excluded.confidence,
                    uncertainty = excluded.uncertainty,
                    source_start = excluded.source_start,
                    source_end = excluded.source_end
                """,
                (
                    obligation["obligation_id"],
                    obligation["clause_id"],
                    obligation["obligation_type"],
                    obligation["obligation_text"],
                    obligation["responsible_party"],
                    obligation["action"],
                    obligation["deadline"],
                    obligation["confidence"],
                    obligation["uncertainty"],
                    obligation["source_start"],
                    obligation["source_end"],
                ),
            )

            extracted_count += 1

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    print("=== OBLIGATION EXTRACTION SUMMARY ===")
    print(f"Clauses processed: {len(clauses)}")
    print(f"Obligations extracted: {extracted_count}")
    print(f"Clauses skipped: {skipped_count}")


if __name__ == "__main__":
    extract_obligations()
