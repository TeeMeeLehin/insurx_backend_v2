from fastapi import APIRouter

router = APIRouter(prefix="/api/payment", tags=["Payment"])

@router.get("/")
async def payment_root():
    return {"message": "Payment module ready"}
