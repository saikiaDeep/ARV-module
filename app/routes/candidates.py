from fastapi import APIRouter
from app.services.excel_service import get_data_from_excel

router = APIRouter()

@router.get("/load-candidates")
async def load_candidates(role: str):
    """Load candidate data from Excel for selected role."""
    try:
        candidates = get_data_from_excel(role)
        return {"success": True, "candidates": candidates}
    except Exception as e:
        return {"success": False, "message": str(e)}
