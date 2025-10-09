from fastapi import APIRouter, HTTPException, Body, status
from controllers.data import get_data, create_data
from fastapi.responses import JSONResponse
from schemas.data import DateCreate, DataListRespone
router = APIRouter()

@router.get("/data", tags=["data"], response_model=DataListRespone)
def get_data_item():
    try:
        data = get_data()
        return data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )



@router.post("/data", tags=["data"])
def create_data_item(payload:DateCreate):
    try:
        value = payload.value
        new_item = create_data(value)
        return new_item
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
