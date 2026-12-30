
import re

from database import get_connection


ROLE_ACCESS = {
    "viewer": ["public"],
    "analyst": ["public", "internal"],
    "compliance_officer": ["public", "internal", "restricted"],
}


# Common words that do not contribute much to document retrieval.
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been",
    "by", "can", "could", "did", "do", "does", "for",
    "from", "how", "i", "in", "is", "it", "may", "must",
    "of", "on", "or", "should", "the", "their", "they",
    "this", "to", "was", "were", "what", "when", "where",
    "which", "who", "whom", "why", "will", "with", "would",
    "you", "your",
}


def normalize_word(word):
    """
    Normalize common English word endings to support
    simple keyword matching, not full linguistic stemming.
    """
    word = word.lower()

    if len(word) > 5 and word.endswith("ies"):
        return word[:-3] + "y"

    if len(word) > 5 and word.endswith("ing"):
        word = word[:-3]

        if (
            len(word) > 2
            and word[-1] == word[-2]
        ):
            word = word[:-1]

        return word

    if len(word) > 4 and word.endswith("ed"):
        return word[:-2]

    if len(word) > 5 and word.endswith("es"):
        word = word[:-2]

        if word.endswith("e") and len(word) > 4:
            word = word[:-1]

        return word

    if len(word) > 4 and word.endswith("s"):
        return word[:-1]

    return word


def extract_keywords(query):
    """
    Extract meaningful keywords from a user's question.
    """
    words = re.findall(r"[a-zA-Z0-9]+", query.lower())

    keywords = []

    for word in words:
        if word in STOP_WORDS or len(word) < 2:
            continue

        normalized = normalize_word(word)

        if normalized and normalized not in keywords:
            keywords.append(normalized)

    return keywords


def validate_role(role):
    if role not in ROLE_ACCESS:
        raise ValueError("Invalid user role.")

    return ROLE_ACCESS[role]


def search_documents(query, role):
    """
    Search accessible documents using keyword matching.

    Access filtering happens in SQL before document content
    is returned. Results are ranked by the number of matched
    keywords.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    allowed_levels = validate_role(role)
    keywords = extract_keywords(query)

    placeholders = ", ".join("?" for _ in allowed_levels)

    connection = get_connection()
    results = []

    try:

        if keywords:

            # Require at least two matching keywords when
            # the question contains two or more keywords.
            minimum_matches = min(2, len(keywords))

            keyword_conditions = " OR ".join(
                [
                    "(c.clause_text LIKE ? "
                    "OR COALESCE(o.obligation_text, '') LIKE ?)"
                    for _ in keywords
                ]
            )

            search_parameters = []

            for keyword in keywords:
                search_term = f"%{keyword}%"
                search_parameters.extend(
                    [search_term, search_term]
                )

            rows = connection.execute(
                f"""
                SELECT
                    d.doc_id,
                    d.title,
                    d.access_level,
                    c.section_ref,
                    c.clause_text,
                    c.source_start,
                    c.source_end,
                    o.obligation_type,
                    o.obligation_text
                FROM documents d
                JOIN clauses c ON c.doc_id = d.doc_id
                LEFT JOIN obligations o
                    ON o.clause_id = c.clause_id
                WHERE d.access_level IN ({placeholders})
                  AND ({keyword_conditions})
                ORDER BY d.doc_id, c.section_ref
                """,
                (*allowed_levels, *search_parameters),
            ).fetchall()

            # Rank and deduplicate matching clauses.
            ranked_results = {}

            for row in rows:

                source_text = row[4] or ""
                obligation_text = row[8] or ""

                searchable_text = (
                    source_text + " " + obligation_text
                ).lower()

                source_words = re.findall(
                    r"[a-zA-Z0-9]+",
                    searchable_text,
                )

                normalized_source_words = {
                    normalize_word(word)
                    for word in source_words
                }

                matched_keywords = [
                    keyword
                    for keyword in keywords
                    if keyword in normalized_source_words
                ]

                if len(matched_keywords) < minimum_matches:
                    continue

                result = {
                    "doc_id": row[0],
                    "title": row[1],
                    "access_level": row[2],
                    "section_ref": row[3],
                    "source_text": row[4],
                    "source_start": row[5],
                    "source_end": row[6],
                    "obligation_type": row[7],
                    "obligation_text": row[8],
                }

                result["_match_score"] = len(matched_keywords)

                key = (row[0], row[3])

                if (
                    key not in ranked_results
                    or result["_match_score"]
                    > ranked_results[key]["_match_score"]
                ):
                    ranked_results[key] = result

            results = list(ranked_results.values())

            results.sort(
                key=lambda item: (
                    -item["_match_score"],
                    item["doc_id"],
                    item["section_ref"],
                )
            )

            # Remove the internal ranking field.
            for result in results:
                result.pop("_match_score")

        connection.execute(
            """
            INSERT INTO access_audit (
                role, doc_id, decision, reason
            )
            VALUES (?, NULL, 'allowed', ?)
            """,
            (
                role,
                (
                    "Search performed within accessible levels: "
                    + ", ".join(allowed_levels)
                ),
            ),
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return results


def get_document(doc_id, role):
    """
    Retrieve a document only if its access level is permitted.
    The access condition is enforced in the SQL query itself.
    """
    allowed_levels = validate_role(role)
    placeholders = ", ".join("?" for _ in allowed_levels)

    connection = get_connection()

    try:
        document = connection.execute(
            f"""
            SELECT doc_id, title, access_level, content
            FROM documents
            WHERE doc_id = ?
              AND access_level IN ({placeholders})
            """,
            (doc_id, *allowed_levels),
        ).fetchone()

        if document:
            decision = "allowed"
            reason = "Document access granted."
        else:
            decision = "denied"
            reason = "Document not found or access not permitted."

        connection.execute(
            """
            INSERT INTO access_audit (
                role, doc_id, decision, reason
            )
            VALUES (?, ?, ?, ?)
            """,
            (role, doc_id, decision, reason),
        )

        connection.commit()

        if document is None:
            return None

        return {
            "doc_id": document[0],
            "title": document[1],
            "access_level": document[2],
            "content": document[3],
        }

    finally:
        connection.close()


def get_audit_logs():
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT role, doc_id, decision, reason, created_at
            FROM access_audit
            ORDER BY audit_id DESC
            """
        ).fetchall()

        return rows

    finally:
        connection.close()


if __name__ == "__main__":
    print("=== ROLE-BASED RETRIEVAL TEST ===")

    test_cases = [
        ("DOC-001", "viewer"),
        ("DOC-002", "viewer"),
        ("DOC-003", "analyst"),
        ("DOC-003", "compliance_officer"),
    ]

    for doc_id, role in test_cases:
        result = get_document(doc_id, role)

        status = "ALLOWED" if result else "DENIED"
        print(f"{role} -> {doc_id}: {status}")

    print("\n=== SEARCH TEST ===")

    test_queries = [
        "Who approves leave requests?",
        "Who is responsible for approving leave requests?",
        "Who reviews employee leave requests?",
        "security",
    ]

    for query in test_queries:
        results = search_documents(query, "viewer")

        print(f"\nQuery: {query}")
        print(f"Results found: {len(results)}")

        for result in results[:5]:
            print(
                f"{result['doc_id']} | "
                f"Section {result['section_ref']} | "
                f"{result['source_text']}"
            )
