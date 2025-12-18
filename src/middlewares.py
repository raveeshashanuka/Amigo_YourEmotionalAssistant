from fastapi import FastAPI
from starlette.middleware.base import BaseHTTPMiddleware
from structlog import get_logger
import time

logger = get_logger()

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        logger.info("Request handled", method=request.method, url=str(request.url), status=response.status_code, duration=process_time)
        return response

def add_logging_middleware(app: FastAPI):
    app.add_middleware(LoggingMiddleware)