import time
import uuid
from typing import List

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

ALLOWED_ORIGIN = "https://dash-em3bkh.example.com"
EMAIL = "23f3000515@ds.study.iitm.ac.in"

app = FastAPI()


class TimingAndIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        request_id = str(uuid.uuid4())
        response = await call_next(request)
        process_time = time.perf_counter() - start
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{process_time:.6f}"
        return response


app.add_middleware(TimingAndIDMiddleware)


@app.middleware("http")
async def cors_middleware(request: Request, call_next):
    origin = request.headers.get("origin")

    # Handle preflight requests directly
    if request.method == "OPTIONS":
        headers = {}
        if origin == ALLOWED_ORIGIN:
            headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
            headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
            headers["Access-Control-Allow-Headers"] = "*"
            headers["Vary"] = "Origin"
        return JSONResponse(content={}, status_code=200, headers=headers)

    response = await call_next(request)

    if origin == ALLOWED_ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
        response.headers["Vary"] = "Origin"

    return response


def parse_values(values: str) -> List[int]:
    parts = [p.strip() for p in values.split(",") if p.strip() != ""]
    return [int(p) for p in parts]


@app.get("/stats")
async def stats(values: str = Query(...)):
    nums = parse_values(values)
    count = len(nums)
    total = sum(nums)
    minimum = min(nums)
    maximum = max(nums)
    mean = total / count

    return {
        "email": EMAIL,
        "count": count,
        "sum": total,
        "min": minimum,
        "max": maximum,
        "mean": mean,
    }


@app.get("/")
async def root():
    return {"status": "ok"}
