from fastapi import FastAPI
from middleware.rate_limiter import RateLimiterMiddleware
from routes.data import router as data_router
import uvicorn

app = FastAPI()

app.add_middleware(RateLimiterMiddleware)
app.include_router(data_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)