
import os
import secrets

from fastapi import FastAPI, HTTPException, Query, Security
from fastapi.security import APIKeyHeader

from service import get_review_queue, get_customer_investigation


app = FastAPI(
    title="Fraud & Risk Intelligence API",
    description="API for customer risk investigation prioritization.",
    version="1.0.0"
)


# =====================================================
# SECURITY CONFIGURATION
# =====================================================

API_KEY = os.getenv("VTEKI_API_KEY")

api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def verify_api_key(api_key: str = Security(api_key_header)):
    if not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="API authentication is not configured."
        )

    if not api_key or not secrets.compare_digest(api_key, API_KEY):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key."
        )


# =====================================================
# API ENDPOINTS
# =====================================================

@app.get("/")
def home():
    return {
        "message": "Fraud & Risk Intelligence API is running",
        "version": "1.0.0"
    }


@app.get("/review-queue", dependencies=[Security(verify_api_key)])
def review_queue(
    as_of: str = Query(default="2026-11-15T00:00:00"),
    limit: int = Query(default=20, ge=1, le=200)
):
    try:
        results = get_review_queue(as_of, limit)

        return {
            "as_of": as_of,
            "total_customers": len(results),
            "review_queue": results
        }

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid as_of datetime format."
        )


@app.get("/customers/{customer_id}", dependencies=[Security(verify_api_key)])
def customer_detail(
    customer_id: str,
    as_of: str = Query(default="2026-11-15T00:00:00")
):
    try:
        result = get_customer_investigation(customer_id, as_of)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found."
            )

        return result

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid as_of datetime format."
        )
