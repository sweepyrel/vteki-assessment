
import json
import re
import hashlib
from pathlib import Path

from database import get_connection, create_tables


BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_PATH = BASE_DIR / "data" / "documents.json"

VALID_ACCESS_LEVELS = {"public", "internal", "restricted"}

REQUIRED_FIELDS = {
    "doc_id",
    "title",
    "issuer",
    "document_type",
    "access_level",
    "effective_date",
    "version",
    "content",
}


def load_documents():
    with open(DOCUMENT_PATH, "r", encoding="utf-8") as file:
        documents = json.load(file)

    if not isinstance(documents, list):
        raise ValueError("Document data must be a JSON list.")

    return documents


def validate_document(document):
    if not isinstance(document, dict):
        raise ValueError("Document must be a JSON object.")

    missing_fields = REQUIRED_FIELDS - document.keys()

    if missing_fields:
        raise ValueError(
            f"Missing required fields: {sorted(missing_fields)}"
        )

    for field in REQUIRED_FIELDS:
        if not isinstance(document[field], str) or not document[field].strip():
            raise ValueError(f"Invalid or empty field: {field}")

    if document["access_level"] not in VALID_ACCESS_LEVELS:
        raise ValueError("Invalid access level.")

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", document["effective_date"]):
        raise ValueError("Invalid effective date format. Use YYYY-MM-DD.")

    if not re.fullmatch(r"\d+(\.\d+)+", document["version"]):
        raise ValueError("Invalid document version.")

    if not re.search(r"(?m)^\d+\.\d+\s+", document["content"]):
        raise ValueError("Document must contain numbered clauses.")


def extract_clauses(content):
    pattern = re.compile(r"(?m)^(\d+\.\d+)\s+")

    matches = list(pattern.finditer(content))

    clauses = []

    for index, match in enumerate(matches):
        start = match.start()
        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(content)
        )

        clause_text = content[start:end].rstrip()

        clauses.append({
            "section_ref": match.group(1),
            "clause_text": clause_text,
            "source_start": start,
            "source_end": start + len(clause_text),
        })

    return clauses


def generate_clause_id(doc_id, section_ref):
    raw_id = f"{doc_id}:{section_ref}"
    return hashlib.sha256(raw_id.encode("utf-8")).hexdigest()[:16]


def ingest_documents():
    create_tables()

    documents = load_documents()

    seen_ids = set()
    inserted_documents = 0
    skipped_documents = 0
    inserted_clauses = 0

    connection = get_connection()

    try:
        for document in documents:
            try:
                validate_document(document)

                doc_id = document["doc_id"]

                if doc_id in seen_ids:
                    raise ValueError("Duplicate document ID in input.")

                seen_ids.add(doc_id)

                clauses = extract_clauses(document["content"])

                if not clauses:
                    raise ValueError("No valid clauses found.")

                connection.execute(
                    """
                    INSERT INTO documents (
                        doc_id,
                        title,
                        issuer,
                        document_type,
                        access_level,
                        effective_date,
                        version,
                        content
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(doc_id) DO UPDATE SET
                        title = excluded.title,
                        issuer = excluded.issuer,
                        document_type = excluded.document_type,
                        access_level = excluded.access_level,
                        effective_date = excluded.effective_date,
                        version = excluded.version,
                        content = excluded.content
                    """,
                    (
                        document["doc_id"],
                        document["title"],
                        document["issuer"],
                        document["document_type"],
                        document["access_level"],
                        document["effective_date"],
                        document["version"],
                        document["content"],
                    )
                )

                for clause in clauses:
                    clause_id = generate_clause_id(
                        doc_id,
                        clause["section_ref"]
                    )

                    connection.execute(
                        """
                        INSERT INTO clauses (
                            clause_id,
                            doc_id,
                            section_ref,
                            clause_text,
                            source_start,
                            source_end
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        ON CONFLICT(clause_id) DO UPDATE SET
                            clause_text = excluded.clause_text,
                            source_start = excluded.source_start,
                            source_end = excluded.source_end
                        """,
                        (
                            clause_id,
                            doc_id,
                            clause["section_ref"],
                            clause["clause_text"],
                            clause["source_start"],
                            clause["source_end"],
                        )
                    )

                    inserted_clauses += 1

                inserted_documents += 1

            except (ValueError, TypeError) as error:
                skipped_documents += 1
                print(
                    f"Skipped document "
                    f"{document.get('doc_id', 'UNKNOWN')}: {error}"
                )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    print("=== DOCUMENT INGESTION SUMMARY ===")
    print(f"Documents processed: {inserted_documents}")
    print(f"Documents skipped: {skipped_documents}")
    print(f"Clauses processed: {inserted_clauses}")


if __name__ == "__main__":
    ingest_documents()
