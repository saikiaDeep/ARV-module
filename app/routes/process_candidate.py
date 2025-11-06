import os
import json
import mimetypes
import traceback
from typing import List
from fastapi import APIRouter, HTTPException, Request
from app.services.excel_service import get_data_from_excel
from app.services.file_service import get_document_paths_from_drive
from app.services.llm_service import (
    initialize_output_schema,
    generate_candidate_report,
    simplify_report_data,
)
from app.config import DOCS_BASE_DIR
from google.genai import types

router = APIRouter()

# Global runtime variables (in-memory cache)
candidates_data = []
jd_text = ""
output_json_schema = {}

# ============================================================
# Helper to update globals when JD is uploaded
# ============================================================
def set_jd_text(new_text: str):
    global jd_text, output_json_schema
    jd_text = new_text
    output_json_schema = initialize_output_schema()

# ============================================================
# API Endpoint
# ============================================================
@router.post("/process-candidate")
async def process_candidate(request: Request):
    """
    Process a single candidate:
    - Loads candidate details from in-memory list
    - Collects documents from disk
    - Calls Gemini for structured verification
    """
    try:
        data = await request.json()
        reference_no = data.get("reference_no")
        role = data.get("role", "AI Engineer")  # Optional, can extend later

        global candidates_data, jd_text, output_json_schema

        if not jd_text:
            raise HTTPException(status_code=400, detail="Job Description not uploaded yet.")

        if not candidates_data:
            # Lazy-load Excel data if not already loaded
            candidates_data = get_data_from_excel(role)

        candidate = next(
            (c for c in candidates_data if str(c["A_ReferenceNo"]) == str(reference_no)), None
        )

        if not candidate:
            raise HTTPException(status_code=404, detail=f"Candidate {reference_no} not found.")

        # Collect candidate documents
        document_paths = get_document_paths_from_drive(reference_no)
        if not document_paths:
            raise HTTPException(status_code=404, detail=f"No documents found for candidate {reference_no}.")

        # Prepare content parts for Gemini
        contents_parts: List[types.Part] = []
        for path in document_paths:
            if not os.path.exists(path):
                continue
            mime_type, _ = mimetypes.guess_type(path)
            mime_type = mime_type or "application/octet-stream"

            try:
                with open(path, "rb") as f:
                    file_bytes = f.read()
                file_part = types.Part.from_bytes(data=file_bytes, mime_type=mime_type)
                contents_parts.append(file_part)
            except Exception as e:
                print(f"Error reading file {path}: {e}")

        if not contents_parts:
            raise HTTPException(status_code=500, detail="Failed to read candidate documents.")

        # Generate LLM report
        reconstructed = generate_candidate_report(candidate, jd_text, output_json_schema, contents_parts)
        if not reconstructed:
            raise HTTPException(status_code=500, detail="LLM did not return any output.")

        simplified_report = simplify_report_data(reconstructed[0])

        return {
            "success": True,
            "report": simplified_report
        }

    except HTTPException as http_err:
        raise http_err
    except Exception as e:
        print(traceback.format_exc())
        return {
            "success": False,
            "message": f"Error processing candidate: {str(e)}"
        }
