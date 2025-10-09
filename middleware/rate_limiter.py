from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import HTTPException, status
from datetime import datetime

# buckets = {
#     "127.0.0.1": {
#         "tokens": 5,
#         "last_refill_time": 1696505000.5
#     }
# }
class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, capacity=1, rate=1, dispatch = None):
        super().__init__(app)
        self.buckets = {}
        self.capacity=capacity
        self.refill_rate=rate


    async def dispatch(self, request, call_next):
        ip = request.client.host
        if ip not in self.buckets:
            self.buckets[ip] = {
                "tokens": 5,
                "last_refill_time": datetime.utcnow()
            }

        bucket = self.buckets[ip]
        now = datetime.utcnow()

        elaspsed_time = (now - bucket["last_refill_time"]).total_seconds()
        refill_tokens = elaspsed_time * self.refill_rate
        bucket["tokens"] = min(self.capacity, refill_tokens+bucket["tokens"])
        bucket["last_refill_time"] = now
        if(bucket["tokens"]> 0):
            bucket["tokens"] -= 1
            response = await call_next(request)
            return response
        else:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many requests")
