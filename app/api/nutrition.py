from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from app.rag.analyzer import HealthAnalyzer

router = APIRouter(prefix="/api/nutrition", tags=["nutrition"])

# Initialize analyzer
analyzer = HealthAnalyzer("datasets")

class AnalysisRequest(BaseModel):
    ingredients: List[str]
    nutritional_data: Optional[Dict] = None
    product_name: str = "Unknown Product"

class AnalysisResponse(BaseModel):
    product_name: str
    health_score: float
    high_risk_ingredients: List[str]
    disease_risks: List[Dict]
    overall_recommendation: str

@router.post("/analyze", response_model=dict)
async def analyze_product(request: AnalysisRequest):
    """
    Analyze a food product's health impact.
    
    Example request:
    ```json
    {
        "ingredients": ["Sugar", "Palm Oil", "Artificial Colors"],
        "nutritional_data": {"sugar": "28g", "sodium": "450mg"},
        "product_name": "Chocolate Cookie"
    }
    ```
    """
    try:
        report = analyzer.analyze_product(
            ingredients=request.ingredients,
            nutritional_data=request.nutritional_data,
            product_name=request.product_name
        )
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ingredient/{ingredient_name}")
async def get_ingredient_info(ingredient_name: str):
    """Get information about a specific ingredient."""
    from app.rag.retriever import IngredientRetriever
    retriever = IngredientRetriever("datasets")
    info = retriever.retrieve_ingredient_info(ingredient_name)
    
    if not info.get("found"):
        raise HTTPException(status_code=404, detail=f"Ingredient '{ingredient_name}' not found")
    
    return info

@router.post("/health-score")
async def calculate_health_score(request: AnalysisRequest):
    """Calculate health score for ingredients."""
    from app.rag.retriever import IngredientRetriever
    retriever = IngredientRetriever("datasets")
    score = retriever.calculate_health_score(
        request.ingredients,
        request.nutritional_data
    )
    return {"health_score": score, "max_score": 10.0}
