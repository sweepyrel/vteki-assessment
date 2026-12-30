import csv
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?62|0)8\d{8,11}(?!\d)")
NIK_RE = re.compile(r"^\d{16}$")

SENSITIVITY_RANK = {
    "public": 0,
    "internal": 1,
    "confidential": 2,
    "restricted": 3,
}


def load_registry():
    with open(DATA_DIR / "source_registry.json", encoding="utf-8-sig") as f:
        return json.load(f)


def load_rows(source):
    path = BASE_DIR / source["file_path"]
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def classify_column(column, values):
    nonempty = [str(v).strip() for v in values if str(v).strip()]
    name = column.lower()
    findings = []

    if not nonempty:
        return findings

    if name in {"nik", "national_id", "national_id_number"}:
        matches = [v for v in nonempty if NIK_RE.fullmatch(v)]
        if matches:
            findings.append({
                "pii_type": "national_id",
                "confidence": "high",
                "sensitivity": "restricted",
                "evidence_count": len(matches),
                "reason": "16-digit values found in an explicitly named national ID column."
            })

    elif "email" in name:
        matches = [v for v in nonempty if EMAIL_RE.search(v)]
        if matches:
            findings.append({
                "pii_type": "email",
                "confidence": "high",
                "sensitivity": "confidential",
                "evidence_count": len(matches),
                "reason": "Email patterns found in a column explicitly identified as email."
            })

    elif "phone" in name or "mobile" in name:
        matches = [v for v in nonempty if PHONE_RE.search(v)]
        if matches:
            findings.append({
                "pii_type": "phone",
                "confidence": "high",
                "sensitivity": "confidential",
                "evidence_count": len(matches),
                "reason": "Phone patterns found in a column explicitly identified as phone."
            })

    elif name in {"name", "full_name", "customer_name", "employee_name"}:
        findings.append({
            "pii_type": "personal_name",
            "confidence": "medium",
            "sensitivity": "confidential",
            "evidence_count": len(nonempty),
            "reason": "Column name indicates personal names."
        })

    else:
        email_matches = sum(bool(EMAIL_RE.search(v)) for v in nonempty)
        phone_matches = sum(bool(PHONE_RE.search(v)) for v in nonempty)

        if email_matches:
            findings.append({
                "pii_type": "possible_email",
                "confidence": "medium" if email_matches >= 2 else "low",
                "sensitivity": "confidential",
                "evidence_count": email_matches,
                "reason": "Email patterns found in an ambiguously named or free-text column."
            })

        if phone_matches:
            findings.append({
                "pii_type": "possible_phone",
                "confidence": "medium" if phone_matches >= 2 else "low",
                "sensitivity": "confidential",
                "evidence_count": phone_matches,
                "reason": "Phone patterns found in an ambiguously named or free-text column."
            })

    return findings


def profile_source(source):
    rows = load_rows(source)
    if not rows:
        return []

    results = []
    for column in rows[0].keys():
        values = [row.get(column, "") or "" for row in rows]
        nonempty = [v for v in values if str(v).strip()]
        findings = classify_column(column, values)

        results.append({
            "source_id": source["source_id"],
            "source_name": source["name"],
            "column_name": column,
            "row_count": len(rows),
            "nonempty_count": len(nonempty),
            "missing_count": len(rows) - len(nonempty),
            "missing_ratio": round((len(rows) - len(nonempty)) / len(rows), 2),
            "unique_count": len(set(str(v) for v in nonempty)),
            "findings": findings
        })

    return results


def evaluate_policy(source, profiles):
    issues = []
    for profile in profiles:
        for finding in profile["findings"]:
            if (
                finding["sensitivity"] == "restricted"
                and source["access_level"] == "public"
            ):
                issues.append({
                    "source_id": source["source_id"],
                    "column_name": profile["column_name"],
                    "issue": "Restricted data detected in a publicly accessible source.",
                    "severity": "high",
                    "recommended_action": "Restrict access and review the data classification."
                })
    return issues


def discover():
    results = []
    for source in load_registry():
        profiles = profile_source(source)
        metadata_missing = [
            field for field in ("owner", "description")
            if not str(source.get(field, "")).strip()
        ]
        results.append({
            "source": source,
            "metadata_missing": metadata_missing,
            "profiles": profiles,
            "policy_issues": evaluate_policy(source, profiles)
        })
    return results


if __name__ == "__main__":
    for result in discover():
        print(
            result["source"]["name"],
            "| columns:", len(result["profiles"]),
            "| missing metadata:", result["metadata_missing"],
            "| findings:", sum(len(p["findings"]) for p in result["profiles"]),
            "| policy issues:", len(result["policy_issues"])
        )
