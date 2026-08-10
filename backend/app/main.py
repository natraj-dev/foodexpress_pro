
from __future__ import annotations

import logging
import os
import time

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.api import api_router
from app.core.config import settings
from app.db.base_class import Base
from app.db.session import engine, SessionLocal

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger("foodexpress")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise online food delivery & restaurant management platform.",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)


@app.middleware("http")
async def monitoring_middleware(request: Request, call_next):
    """MODULE 50: API Monitoring -- records latency and error rate for every request."""
    from app.services.monitoring_service import record_request

    start = time.time()
    response = await call_next(request)
    duration_ms = (time.time() - start) * 1000
    record_request(duration_ms, is_error=response.status_code >= 500)
    return response


STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(os.path.join(STATIC_DIR, "uploads"), exist_ok=True)
os.makedirs(os.path.join(STATIC_DIR, "reports"), exist_ok=True)
os.makedirs(os.path.join(STATIC_DIR, "backups"), exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": exc.errors()})


@app.on_event("startup")
def on_startup() -> None:
    # Import models package so every table is registered on Base.metadata before create_all runs.
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    logger.info("Database schema ready (%s).",
                settings.DATABASE_URL.split("://")[0])

    # Ensure the singleton platform settings row exists.
    db = SessionLocal()
    try:
        from app.services.settings_service import get_settings_row
        get_settings_row(db)

        # Seed a default ADMIN account on first run so there's always a way in.
        from app.core.security import hash_password
        from app.models.user import User, UserRole

        if not db.query(User).filter(User.role == UserRole.ADMIN).first():
            admin = User(
                full_name="Platform Administrator",
                email="admin@foodexpresspro.com",
                hashed_password=hash_password("Admin@12345"),
                role=UserRole.ADMIN,
                is_active=True,
                is_email_verified=True,
            )
            db.add(admin)
            db.commit()
            logger.warning(
                "Seeded default admin account -> email: admin@foodexpresspro.com | password: Admin@12345 "
                "(CHANGE THIS IMMEDIATELY in any non-local environment)."
            )

        # Seed the three default membership plans on first run (MODULE 42).
        from app.models.membership import MembershipPlan, MembershipTier

        if not db.query(MembershipPlan).first():
            db.add_all(
                [
                    MembershipPlan(tier=MembershipTier.SILVER, price=99.0, duration_days=30,
                                   discount_percent=5.0, free_delivery=False, perks_description="5% off every order."),
                    MembershipPlan(tier=MembershipTier.GOLD, price=199.0, duration_days=30, discount_percent=10.0,
                                   free_delivery=True, perks_description="10% off every order + free delivery."),
                    MembershipPlan(tier=MembershipTier.PLATINUM, price=349.0, duration_days=30, discount_percent=15.0,
                                   free_delivery=True, perks_description="15% off every order, free delivery, and priority support."),
                ]
            )
            db.commit()
            logger.info(
                "Seeded default membership plans (Silver/Gold/Platinum).")
    finally:
        db.close()

    from app.services.scheduler_service import start_scheduler

    start_scheduler()


@app.get("/api/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": settings.PROJECT_NAME}


@app.get("/", tags=["Health"])
def root():
    return {"message": f"{settings.PROJECT_NAME} API is running.", "docs": "/api/docs"}
