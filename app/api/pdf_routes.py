"""API endpoints for PDF report generation."""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from typing import Optional, List
import io
from app.services.pdf_report_service import PDFReportGenerator
from app.services.health_service import HealthService
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/api/reports", tags=["reports"])

# Request models
class PDFReportRequest(BaseModel):
    """Request model for PDF report generation."""
    product_name: str
    ingredients: List[str]
    health_score: float
    high_risk_ingredients: List[str]
    medium_risk_ingredients: List[str]
    low_risk_ingredients: List[str]
    disease_risks: Optional[List[dict]] = None
    recommendation: str
    better_alternatives: Optional[List[str]] = None
    key_concerns: Optional[List[str]] = None
    positive_aspects: Optional[List[str]] = None
    score_explanation: Optional[str] = None
    overall_risk: Optional[str] = None
    personalized_recommendation: Optional[str] = None
    frequency_suggestion: Optional[str] = None


@router.post("/generate-pdf")
async def generate_pdf_report(request: PDFReportRequest) -> StreamingResponse:
    """
    Generate PDF report from analysis data.
    
    Example:
    ```json
    {
        "product_name": "Chocolate Biscuit",
        "ingredients": ["Sugar", "Palm Oil"],
        "health_score": 3.0,
        "high_risk_ingredients": ["Sugar"],
        "medium_risk_ingredients": ["Palm Oil"],
        "low_risk_ingredients": [],
        "recommendation": "Consume cautiously",
        "overall_risk": "High"
    }
    ```
    """
    try:
        # Convert request to analysis format
        analysis = {
            "product_name": request.product_name,
            "ingredients": request.ingredients,
            "health_score": request.health_score,
            "high_risk_ingredients": request.high_risk_ingredients,
            "medium_risk_ingredients": request.medium_risk_ingredients,
            "low_risk_ingredients": request.low_risk_ingredients,
            "disease_risks": request.disease_risks or [],
            "recommendation": request.recommendation,
            "better_alternatives": request.better_alternatives or [],
            "key_concerns": request.key_concerns or [],
            "positive_aspects": request.positive_aspects or [],
            "score_explanation": request.score_explanation or "Analysis completed",
            "overall_risk": request.overall_risk or "Unknown",
            "total_ingredients": len(request.ingredients),
            "analyzed_ingredients": request.ingredients
        }
        
        # Generate PDF
        pdf_gen = PDFReportGenerator()
        pdf_bytes = pdf_gen.generate_report(
            health_analysis=analysis,
            return_bytes=True
        )
        
        # Return as downloadable file
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={request.product_name.replace(' ', '_')}_report.pdf"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-pdf-with-image")
async def generate_pdf_with_image(
    health_data: str = Form(...),
    image: Optional[UploadFile] = File(None)
) -> StreamingResponse:
    """
    Generate PDF report with optional image upload.
    
    Args:
        health_data: JSON string of health analysis
        image: Optional image file
    """
    import json
    import tempfile
    import os
    
    try:
        # Parse health data
        health_analysis = json.loads(health_data)
        
        # Save image temporarily if provided
        image_path = None
        if image:
            # Create temp directory
            temp_dir = tempfile.gettempdir()
            image_path = os.path.join(temp_dir, image.filename)
            
            # Save image
            with open(image_path, 'wb') as f:
                content = await image.read()
                f.write(content)
        
        # Generate PDF
        pdf_gen = PDFReportGenerator()
        pdf_bytes = pdf_gen.generate_report(
            health_analysis=health_analysis,
            image_path=image_path,
            return_bytes=True
        )
        
        # Clean up temp image
        if image_path and os.path.exists(image_path):
            os.remove(image_path)
        
        # Return as downloadable file
        product_name = health_analysis.get('product_name', 'report')
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={product_name.replace(' ', '_')}_report.pdf"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-full-report")
async def generate_full_report(
    ingredients: List[str] = Form(...),
    nutritional_data: Optional[str] = Form(None),
    product_name: str = Form("Unknown Product"),
    user_age: Optional[int] = Form(None),
    health_conditions: Optional[str] = Form(None),
    allergies: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None)
) -> StreamingResponse:
    """
    Generate full report with analysis and recommendations.
    
    This endpoint:
    1. Analyzes the product
    2. Generates personalized recommendations
    3. Creates and returns PDF
    """
    import json
    import tempfile
    import os
    
    try:
        # Parse nutritional data
        nutritional_dict = {}
        if nutritional_data:
            try:
                nutritional_dict = json.loads(nutritional_data)
            except:
                pass
        
        # Initialize services
        health_service = HealthService("datasets")
        recommendation_service = RecommendationService("datasets")
        
        # Analyze product
        analysis = health_service.analyze_product(
            ingredients=ingredients,
            nutritional_data=nutritional_dict,
            product_name=product_name
        )
        
        # Generate recommendations if user profile provided
        recommendations = None
        if user_age:
            health_conds = health_conditions.split(',') if health_conditions else []
            allergies_list = allergies.split(',') if allergies else []
            
            user_profile = recommendation_service.create_user_profile(
                age=user_age,
                dietary_restrictions=[],
                health_conditions=health_conds,
                allergies=allergies_list
            )
            
            recommendations = recommendation_service.generate_personalized_recommendations(
                analysis, user_profile
            )
        
        # Save image temporarily if provided
        image_path = None
        if image:
            temp_dir = tempfile.gettempdir()
            image_path = os.path.join(temp_dir, image.filename)
            
            with open(image_path, 'wb') as f:
                content = await image.read()
                f.write(content)
        
        # Generate PDF
        pdf_gen = PDFReportGenerator()
        pdf_bytes = pdf_gen.generate_report(
            health_analysis=analysis,
            recommendations=recommendations,
            image_path=image_path,
            return_bytes=True
        )
        
        # Clean up temp image
        if image_path and os.path.exists(image_path):
            os.remove(image_path)
        
        # Return as downloadable file
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={product_name.replace(' ', '_')}_full_report.pdf"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/template")
async def get_report_template():
    """Get template data for PDF report generation."""
    return {
        "template_name": "NutriGuard AI Health Report",
        "sections": [
            "header",
            "product_info",
            "uploaded_image",
            "ocr_results",
            "ingredient_analysis",
            "health_score",
            "disease_risks",
            "recommendations",
            "detailed_analysis",
            "footer"
        ],
        "example_request": {
            "product_name": "Chocolate Biscuit",
            "ingredients": ["Sugar", "Palm Oil", "Refined Wheat Flour"],
            "health_score": 3.0,
            "high_risk_ingredients": ["Sugar"],
            "medium_risk_ingredients": ["Palm Oil"],
            "low_risk_ingredients": [],
            "recommendation": "Consume cautiously",
            "overall_risk": "High"
        }
    }
