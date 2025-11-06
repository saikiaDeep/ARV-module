import os
from fastapi import APIRouter, UploadFile, File
from app.services.pdf_service import extract_pdf_text
from app.routes.process_candidate import set_jd_text  # reuse setter to update global JD
from app.config import UPLOAD_FOLDER

router = APIRouter()

@router.post("/upload-jd")
async def upload_jd(jd_file: UploadFile = File(...)):
    """Upload and extract job description PDF."""
    try:
        file_path = os.path.join(UPLOAD_FOLDER, jd_file.filename)

        # Save uploaded PDF
        with open(file_path, "wb") as f:
            f.write(await jd_file.read())

        # Extract text
        jd_text = extract_pdf_text(file_path)
        if not jd_text or len(jd_text.strip()) < 50:
            return {
                "success": False,
                "message": "PDF extraction returned too little text. File may be scanned or image-only."
            }

        # Set globally
        set_jd_text(jd_text)

        return {
            "success": True,
            "message": f"JD text extracted successfully ({len(jd_text)} characters)."
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"Error processing JD file: {str(e)}"
        }
