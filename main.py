from fastapi import FastAPI, status, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

promo_codes_db = {
    "SUMMER25": {"code": "SUMMER25", "discount_rate": 0.15, "max_budget": 50000000, "is_active": True},
    "WELCOME50": {"code": "WELCOME50", "discount_rate": 0.50, "max_budget": 10000000, "is_active": False}
}

class PromoInternal(BaseModel):
    code: str
    discount_rate: float
    max_budget: int  
    is_active: bool

class PromoPublic(BaseModel):
    code: str
    discount_rate: float


@app.exception_handler(HTTPException)
def global_http_exception_handler(request: Request, exception: HTTPException):
    error_type = "Bad Request"
    if exception.status_code == 404:
        error_type = "Not Found"
    elif exception.status_code == 401:
        error_type = "Unauthorized"
    elif exception.status_code == 403:
        error_type = "Forbidden"

    return JSONResponse(
        status_code=exception.status_code,
        content={
            "statusCode": exception.status_code,
            "data": None,
            "error": error_type,
            "message": exception.detail,
            "timestamp": datetime.now().isoformat(),
            "path": request.url.path
        }
    )


@app.get("/promos/{code}", response_model=PromoPublic, status_code=status.HTTP_200_OK)
def get_promo_detail(code: str):    
    if code not in promo_codes_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mã giảm giá không tồn tại"
        )
        
    avaiable = promo_codes_db[code.upper()]
    
    if not avaiable["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã giảm giá đã hết hạn sử dụng"
        )
        
    return avaiable