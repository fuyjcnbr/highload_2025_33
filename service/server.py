from typing import Any
import sys
import hashlib
import re
import json
import asyncio
import aiopg
import aiohttp
import httpx
from dataclasses import dataclass, field
from random import randint
import os
import time
import random

from prometheus_client import Counter, Histogram, CollectorRegistry, generate_latest, CONTENT_TYPE_LATEST


import uvicorn
import jwt
from pydantic import BaseModel
from fastapi import FastAPI, Response, status, Request, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException




# async def http_exception_handler(request: Request, exc: StarletteHTTPException):
#     # same logic as above
#     pass
#
#
# exception_handlers = {
#     StarletteHTTPException: http_exception_handler
# }

# app = FastAPI(exception_handlers=exception_handlers)
app = FastAPI()


prometheus_registry = CollectorRegistry()

metric_requests_total = Counter(
    'metric_requests_total',
    'metric total requests',
    ['method', 'endpoint', 'status_code'],
    registry=prometheus_registry
)

metric_http_5xx_total = Counter(
    'metric_http_5xx_total',
    'metric total http 5xx',
    ['method', 'endpoint', 'status_code'],
    registry=prometheus_registry
)

metric_request_latency_seconds = Histogram(
    'metric_request_latency_seconds',
    'metric request latency seconds',
    ['method', 'endpoint'],
    registry=prometheus_registry
)


# http_requests_total = Counter(
#     'http_requests_total',
#     'Total number of HTTP requests',
#     ['method', 'endpoint', 'status_code'],
#     registry=prometheus_registry
# )
#
# http_request_duration_seconds = Histogram(
#     'http_request_duration_seconds',
#     'HTTP request duration in seconds',
#     ['method', 'endpoint'],
#     registry=prometheus_registry
# )
#
# api_calls_total = Counter(
#     'api_calls_total',
#     'Total number of API calls by type',
#     ['api_type'],
#     registry=prometheus_registry
# )
#
# http_errors_4xx_total = Counter(
#     'http_errors_4xx_total',
#     'Total number of 4xx HTTP errors',
#     ['endpoint', 'status_code'],
#     registry=prometheus_registry
# )
#
# http_errors_5xx_total = Counter(
#     'http_errors_5xx_total',
#     'Total number of 5xx HTTP errors',
#     ['endpoint', 'status_code'],
#     registry=prometheus_registry
# )


def substitute_ids_in_path(path: str) -> str:
    parts = path.split('/')
    if len(parts) == 3 and parts[0] == "" and parts[2] == "get_user_data":
        return "/{user_id}/get_user_data"
    return path


# @app.exception_handler(StarletteHTTPException)
# async def http_exception_handler(request: Request, exc: StarletteHTTPException):
#     # Do some logging here
#     print(f"http_exception_handler exc.detail={exc.detail}")
#     return JSONResponse(content={"detail": exc.detail}, status_code=exc.status_code)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()

    try:
        response = await call_next(request)
    except Exception as e:
        response = JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": f"500"}
        )
    # response = await call_next(request)
    latency = time.time() - start_time

    # path = request.url.path
    # parts = path.split('/')
    # path = '/'.join([x if is_api_keyword(x) else "{id}" for x in parts])
    # if path.startswith('/api/'):
    #     parts = path.split('/')
    #     if len(parts) > 3 and parts[3].isdigit():
    #         parts[3] = '{id}'
    #         path = '/'.join(parts)
    path = substitute_ids_in_path(request.url.path)

    metric_requests_total.labels(
        method=request.method,
        endpoint=path,
        status_code=str(response.status_code)
    ).inc()

    metric_request_latency_seconds.labels(
        method=request.method,
        endpoint=path
    ).observe(latency)


    # http_requests_total.labels(
    #     method=request.method,
    #     endpoint=path,
    #     status_code=str(response.status_code)
    # ).inc()
    #
    # http_request_duration_seconds.labels(
    #     method=request.method,
    #     endpoint=path
    # ).observe(duration)


    # if path.startswith('/api/'):
    #     api_type = path.split('/')[2] if len(path.split('/')) > 2 else 'unknown'
    #     api_calls_total.labels(api_type=api_type).inc()


    status_code = response.status_code
    # if 400 <= status_code < 500:
    #     http_errors_4xx_total.labels(endpoint=path, status_code=str(status_code)).inc()
    # elif status_code >= 500:
    #     http_errors_5xx_total.labels(endpoint=path, status_code=str(status_code)).inc()

    # print(f"=========================metrics_middleware path={path}")
    # print(f"=========================metrics_middleware status_code={status_code}")
    # print(f"=========================metrics_middleware metric_http_5xx_total._labelnames={metric_http_5xx_total._labelnames}")

    if 500 <= status_code < 600:
        metric_http_5xx_total.labels(method=request.method, endpoint=path, status_code=str(status_code)).inc()


    return response


@app.get("/health")
async def healthcheck():
    return {"message": "ok"}

@app.get("/get_test_data")
async def get_test_data():
    x = random.uniform(0, 1)
    await asyncio.sleep(x)
    if x > 0.1:
        # a = 1 / 0
        raise HTTPException(status_code=500, detail=f"x={x}: 500")
        # return JSONResponse(
        #     status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        #     content={"message": f"x={x}: 500"}
        # )
    return {"data": "test_data"}

@app.get("/{user_id}/get_user_data")
async def get_user_data(user_id: str):
    await asyncio.sleep(0.1)
    return {"user_id": user_id, "data": "user_data"}

@app.get("/metrics")
async def metrics():
    return PlainTextResponse(
        generate_latest(prometheus_registry),
        media_type=CONTENT_TYPE_LATEST
    )

@app.post("/dialog/{user_id}/send")
async def dialog_send(user_id: int):
    x = random.uniform(0, 1)
    await asyncio.sleep(x)
    if x < 0.9:
        return {"user_id": user_id}
    else:
        return {"message": "database error"}

@app.post("/dialog/{user_id}/list")
async def dialog_list(user_id: int):
    x = random.uniform(0, 1)
    await asyncio.sleep(x)
    return {"message": {"1": "lala", "2": "gaga"}}



def receive_signal(signalNumber, frame):
    print("Received:", signalNumber)
    sys.exit()


@app.on_event("startup")
async def startup_event():
    import signal
    signal.signal(signal.SIGINT, receive_signal)


if __name__ == "__main__":
    uvicorn.run(app, port=8223, host="0.0.0.0")
