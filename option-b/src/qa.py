
from retrieval import search_documents

def answer_question(question, role):
    """
    Answer a question using only clauses retrieved
    within the user's permitted access level.
    """
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    results = search_documents(question, role)

    if not results:
        return {
            "answer": (
                "Insufficient evidence: no accessible document "
                "contains information relevant to this question."
            ),
            "citations": [],
            "evidence": [],
        }

    evidence = []
    citations = []

    for result in results:
        citation = (
            f"{result['doc_id']} "
            f"Section {result['section_ref']}"
        )

        evidence.append({
            "doc_id": result["doc_id"],
            "section_ref": result["section_ref"],
            "source_text": result["source_text"],
        })

        if citation not in citations:
            citations.append(citation)

    answer_lines = [
        "The following source clauses contain relevant information:"
    ]

    for item in evidence:
        answer_lines.append(
            f"- {item['source_text']} "
            f"[{item['doc_id']} Section {item['section_ref']}]"
        )

    return {
        "answer": "\n".join(answer_lines),
        "citations": citations,
        "evidence": evidence,
    }


if __name__ == "__main__":
    test_cases = [
        {
            "question": "security incidents",
            "role": "analyst",
        },
        {
            "question": "financial approval",
            "role": "viewer",
        },
        {
            "question": "vendor security assessment",
            "role": "compliance_officer",
        },
    ]

    for test in test_cases:
        print("\n" + "=" * 60)
        print(f"Role: {test['role']}")
        print(f"Question: {test['question']}")

        result = answer_question(
            test["question"],
            test["role"],
        )

        print("\nAnswer:")
        print(result["answer"])

        print("\nCitations:")
        print(result["citations"])
