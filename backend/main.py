import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from database import create_tables, SessionLocal
from models import User
from services.auth_service import hash_password
from seed_scholarships import seed

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Creating database tables...")
    create_tables()

    # Seed scholarships
    logger.info("Seeding scholarships...")
    seed()

    # Create default admin
    db = SessionLocal()
    try:
        admin_email = os.getenv("ADMIN_EMAIL", "admin@scholarshipfinder.com")
        admin_password = os.getenv("ADMIN_PASSWORD", "Admin@123456")
        existing_admin = db.query(User).filter(User.email == admin_email).first()
        if not existing_admin:
            admin = User(
                full_name="Platform Admin",
                email=admin_email,
                hashed_password=hash_password(admin_password),
                role="admin",
            )
            db.add(admin)
            db.commit()
            logger.info(f"Default admin created: {admin_email}")
        else:
            logger.info("Admin user already exists")
    finally:
        db.close()

    yield
    # Shutdown
    logger.info("Shutting down...")


app = FastAPI(
    title="AI Scholarship Finder",
    description="AI-powered scholarship matching and application assistance platform",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include routers
from routers.auth import router as auth_router
from routers.profile import router as profile_router
from routers.scholarships import router as scholarships_router
from routers.matches import router as matches_router
from routers.statements import router as statements_router
from routers.cover_letters import router as cover_letters_router
from routers.tracker import router as tracker_router
from routers.deadlines import router as deadlines_router
from routers.admin import router as admin_router

app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(scholarships_router)
app.include_router(matches_router)
app.include_router(statements_router)
app.include_router(cover_letters_router)
app.include_router(tracker_router)
app.include_router(deadlines_router)
app.include_router(admin_router)


@app.get("/")
def root():
    return {
        "message": "AI Scholarship Finder API",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
