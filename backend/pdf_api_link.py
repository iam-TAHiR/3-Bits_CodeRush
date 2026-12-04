from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Callable, Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .pdf_helper import (
    child_profile_pdf,
    mother_profile_pdf,
    children_full_table_pdf,
    home_records_full_table_pdf,
    pregnancies_full_table_pdf,
    visits_full_table_pdf,
    children_vaccination_report_pdf,
    mother_vaccination_report_pdf,
    household_consolidated_profile_pdf,
    pregnancy_status_report_pdf,
    individual_visit_report_pdf
)

# By default, the database is expected beside this api_link.py file.
# Set ASHA_DB_PATH in the environment if your database is elsewhere.
BASE_DIR = Path(__file__).resolve().parent
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = (
    PROJECT_ROOT
    / "backend"
    / "asha_data.db"
).resolve()
INSTITUTE_NAME = os.getenv("ASHA_INSTITUTE_NAME", "ASHA SAKHI")

app = FastAPI(
    title="ASHA Sakhi PDF Reports API",
    version="1.0.0",
    description="API bridge for the ASHA Sakhi PDF report functions.",
)

# Development CORS. For production, replace "*" with your exact frontend origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)


def ensure_database() -> None:
    if not DB_PATH.is_file():
        raise HTTPException(
            status_code=500,
            detail=f"Database file not found: {DB_PATH}. Set ASHA_DB_PATH or place asha_data.db beside api_link.py.",
        )


def to_pdf_bytes(result: Any) -> bytes:
    """Normalize BytesIO, bytes, or a readable file-like result into PDF bytes."""
    if result is None:
        raise HTTPException(status_code=500, detail="The PDF function returned None.")

    if isinstance(result, bytes):
        data = result
    elif isinstance(result, bytearray):
        data = bytes(result)
    elif hasattr(result, "getvalue"):
        data = result.getvalue()
    elif hasattr(result, "read"):
        if hasattr(result, "seek"):
            result.seek(0)
        data = result.read()
    else:
        raise HTTPException(
            status_code=500,
            detail=f"Unsupported PDF result type: {type(result).__name__}. Expected BytesIO or bytes.",
        )

    if not data:
        raise HTTPException(status_code=500, detail="The PDF function returned an empty file.")
    if not data.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=500,
            detail="The function returned data, but it does not have a valid PDF header.",
        )
    return data


def send_pdf(
    generator: Callable[..., Any],
    *args: Any,
    filename: str,
) -> StreamingResponse:
    ensure_database()
    try:
        # All report functions receive db_path first. Keep their internal logic unchanged.
        result = generator(str(DB_PATH), *args)
        pdf_data = to_pdf_bytes(result)
    except HTTPException:
        raise
    except Exception as exc:
        # Full traceback is available in the Uvicorn console.
        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed in {generator.__name__}: {exc}",
        ) from exc

    return StreamingResponse(
        io.BytesIO(pdf_data),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Length": str(len(pdf_data)),
            "Cache-Control": "no-store",
        },
    )


@app.get("/")
def root():
    return {
        "application": "ASHA Sakhi PDF Reports API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "database_exists": DB_PATH.is_file(),
        "database_path": str(DB_PATH),
    }


# 1. Individual child profile
@app.get("/reports/child/{beneficiary_id}")
def download_child_report(beneficiary_id: str):

    ensure_database()

    try:
        pdf = child_profile_pdf(
            beneficiary_id=beneficiary_id,
            db_path=str(DB_PATH),
            institute_name=INSTITUTE_NAME
        )

        # Support BytesIO or bytes
        if isinstance(pdf, bytes):
            pdf = BytesIO(pdf)

        pdf.seek(0)

        return StreamingResponse(
            pdf,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    f'attachment; filename="child_{beneficiary_id}.pdf"'
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate PDF: {e}"
        )

# 2. Individual mother profile
from fastapi.responses import StreamingResponse
from io import BytesIO

@app.get("/reports/mother/{beneficiary_id}")
def download_mother_report(beneficiary_id: str):

    ensure_database()

    try:
        pdf = mother_profile_pdf(
            beneficiary_id=beneficiary_id,
            db_path=str(DB_PATH),
            institute_name=INSTITUTE_NAME
        )

        # Support BytesIO or bytes
        if isinstance(pdf, bytes):
            pdf = BytesIO(pdf)

        pdf.seek(0)

        return StreamingResponse(
            pdf,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    f'attachment; filename="mother_{beneficiary_id}.pdf"'
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate PDF: {e}"
        )
    
# 3. Full registers
FULL_TABLE_GENERATORS = {
    "children": children_full_table_pdf,
    "home_records": home_records_full_table_pdf,
    "pregnancies": pregnancies_full_table_pdf,
    "visits": visits_full_table_pdf,
}


@app.get("/reports/full-table/{table_name}")
def report_full_table(table_name: str):
    generator = FULL_TABLE_GENERATORS.get(table_name.strip().lower())
    if generator is None:
        raise HTTPException(
            status_code=404,
            detail="Unknown table. Allowed values: children, home_records, pregnancies, visits.",
        )
    return send_pdf(generator, filename=f"{table_name.lower()}_full_register.pdf")


# 4. Vaccination reports
@app.get("/reports/children/vaccination")
def report_children_vaccination():
    return send_pdf(
        children_vaccination_report_pdf,
        filename="children_vaccination_report.pdf",
    )


@app.get("/reports/mothers/vaccination")
def report_mothers_vaccination():
    return send_pdf(
        mother_vaccination_report_pdf,
        filename="mother_vaccination_report.pdf",
    )


# 5. Consolidated household profile
@app.get("/reports/household/{beneficiary_id}")
def report_household(beneficiary_id: str):
    return send_pdf(
        household_consolidated_profile_pdf,
        beneficiary_id,
        filename=f"household_profile_{beneficiary_id}.pdf",
    )


# 6. Pregnancy status-filtered report
@app.get("/reports/pregnancies/status")
def report_pregnancy_status(
    status: str = Query(default="ALL", description="Pregnancy status, or ALL"),
):
    safe_status = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in status)
    return send_pdf(
        pregnancy_status_report_pdf,
        status,
        filename=f"pregnancy_status_{safe_status}.pdf",
    )


# 7. Individual visit report
@app.get("/reports/visit/{visit_id}")
def report_visit(visit_id: str):
    return send_pdf(
        individual_visit_report_pdf,
        visit_id,
        filename=f"visit_{visit_id}.pdf",
    )


# 8. Visit flag-filtered report
@app.get("/reports/visits/flag")
def report_visits_by_flag(
    flag: str = Query(default="ALL", description="Visit flag, or ALL"),
):
    safe_flag = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in flag)
    return send_pdf(
        flag,
        filename=f"visits_flag_{safe_flag}.pdf",
    )
