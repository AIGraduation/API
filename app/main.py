from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

from app.database.database import engine, Base
from app.routes import text_routes, image_routes, health_routes

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=os.getenv("APP_NAME", "Disaster Detection API"),
    version=os.getenv("APP_VERSION", "1.0.0"),
    description="AI-powered natural disaster detection and analysis system"
)

# CORS Configuration (allow React frontend to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (for uploaded images)
if not os.path.exists("uploads"):
    os.makedirs("uploads")

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(health_routes.router, prefix="/api", tags=["Health"])
app.include_router(text_routes.router, prefix="/api/text", tags=["Text Analysis"])
app.include_router(image_routes.router, prefix="/api/image", tags=["Image Analysis"])

# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": "Disaster Detection API is running",
        "version": os.getenv("APP_VERSION", "1.0.0"),
        "endpoints": {
            "health": "/api/health",
            "text_analysis": "/api/text/analyze",
            "image_analysis": "/api/image/analyze"
        }
    }