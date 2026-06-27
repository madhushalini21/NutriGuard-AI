from fastapi import FastAPI

from app.config import settings
from app.api.food import router as food_router
from app.api.ocr import router as ocr_router
from app.api.nutrition import router as nutrition_router
from app.api.pdf_routes import router as pdf_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="AI-powered Food Safety & Personalized Nutrition Assistant",
    version=settings.VERSION
)

# Register API Routers
app.include_router(food_router)
app.include_router(ocr_router)
app.include_router(nutrition_router)
app.include_router(pdf_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to NutriGuard AI 🚀",
        "version": settings.VERSION
    }


@app.get("/health")
def health():
    return {
        "status": "Running",
        "project": settings.PROJECT_NAME
    }