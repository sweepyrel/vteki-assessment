
import re


def extract_invoice_details(request_text):
    invoice_match = re.search(
        r"\bINV[- ]?\d+\b",
        request_text,
        re.IGNORECASE
    )

    amount_patterns = [
        r"IDR\s*([\d.,]+)",
        r"Rp\.?\s*([\d.,]+)"
    ]

    amount = None

    for pattern in amount_patterns:
        match = re.search(
            pattern,
            request_text,
            re.IGNORECASE
        )

        if match:
            raw_amount = match.group(1)
            digits = re.sub(r"[^\d]", "", raw_amount)

            if digits:
                amount = int(digits)
                break

    return {
        "invoice_number": (
            invoice_match.group(0).upper()
            if invoice_match else None
        ),
        "amount": amount
    }


def extract_leave_details(request_text):
    dates = re.findall(
        r"\b\d{4}-\d{2}-\d{2}\b",
        request_text
    )

    return {
        "dates": dates
    }
