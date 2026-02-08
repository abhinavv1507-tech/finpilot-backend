from fastapi import APIRouter, HTTPException, Query
from schemas.wrap import MonthlyWrapResponse
from services import wrap_service

router = APIRouter(tags=["Monthly Wrap"])

@router.get("/dashboard/monthly-wrap", response_model=MonthlyWrapResponse)
def get_monthly_wrap(
    user_id: str = Query(..., description="The ID of the user"),
    year: int = Query(..., description="Year (e.g., 2026)"),
    month: int = Query(..., description="Month (1-12)")
):
    try:
        return wrap_service.generate_monthly_wrap(user_id, year, month)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))