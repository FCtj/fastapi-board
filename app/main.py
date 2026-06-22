import logging
import time

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from fastapi import Request, Depends, HTTPException
from fastapi.responses import HTMLResponse

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

from app.templates import templates
from app.config import settings
from app.routers import board, auth, comment
from app.logging_config import setup_logging

setup_logging()

logger = logging.getLogger(__name__)

app = FastAPI()

is_production = settings.app_env == "production"

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie=settings.session_cookie_name,
    max_age=settings.session_max_age,
    same_site="lax",
    https_only=is_production
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(board.router)
app.include_router(auth.router)
app.include_router(comment.router)

@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    start_time = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception:
        duration_ms = (time.perf_counter() - start_time) * 1000

        logger.error(
            "%s %s failed %.2fms",
            request.method,
            request.url.path,
            duration_ms
        )

        raise

    duration_ms = (time.perf_counter() - start_time) * 1000

    logger.info(
        "%s %s %s %.2fms",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms
    )

    return response

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)

    # nosiff 브라우저가 서버가 준 Content-Type을 무시하고 대충 이거 JS인가? 하고 추측하는 걸 막는다.
    # X-Frame-Options: DENY 다른 사이트가내 페이지를 iframe 안에 넣는걸 막는다. 클릭재킹 방어 도움
    # Referrer-Policy: strict-origin-when-cross-origin 다른 사이트로 이동할 때 Referer 정보를 너무 자세히 보내지않게 한다.
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    return response

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    message_map = {
        401: "로그인이 필요합니다.",
        403: "접근 권한이 없습니다.",
        404: "페이지를 찾을 수 없습니다."
    }

    message = message_map.get(exc.status_code, exc.detail)

    return templates.TemplateResponse(
        request=request,
        name="errors/error.html",
        context={
            "status_code": exc.status_code,
            "message": message
        },
        status_code=exc.status_code
    )

@app.exception_handler(Exception)
def internal_server_error_handler(request: Request, exc: Exception):
    logger.exception("Unhandled server error")

    return templates.TemplateResponse(
        request=request,
        name="errors/error.html",
        context={
            "status_code": 500,
            "message": "서버 오류가 발생했습니다. 잠시 후 다시 시도하세요"
        },
        status_code=500
    )

@app.get("/ready")
def readiness_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database" : "ok",
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Service is not ready"
        )

@app.get("/health")
def health_check():
    return {
        "status" : "ok"
    }