from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from collections import deque
import time
import uuid

EMAIL = "24f1002646@ds.study.iitm.ac.in"

app = FastAPI()

start_time = time.time()

# Prometheus counter
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests"
)

# Store last 100 logs
logs = deque(maxlen=100)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    http_requests_total.inc()

    request_id = str(uuid.uuid4())

    logs.append({
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id
    })

    response = await call_next(request)
    return response


@app.get("/")
def home():
    return {"status": "running"}


@app.get("/work")
def work(n: int):
    # simulate work
    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/healthz")
def health():
    return {
        "status": "ok",
        "uptime_s": time.time() - start_time
    }


@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/logs/tail")
def tail(limit: int = 10):
    return list(logs)[-limit:]