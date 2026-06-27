#!/usr/bin/env python
"""
Phase 10: PDF Report Generation Test

This script demonstrates the complete PDF report generation workflow.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Handle Unicode encoding for Windows
import os
if sys.platform == 'win32':
    os.system('chcp 65001')

from app.services.health_service import HealthService
from app.services.recommendation_service import RecommendationService
from app.services.pdf_report_service import PDFReportGenerator
import json

def test_pdf_generation():
    """Test PDF report generation."""
    
    print("\n" + "="*70)
    print("PHASE 10: PDF REPORT GENERATION TEST")
    print("="*70)
    
    # Initialize services
    print("\nINITIALIZING SERVICES...")
    health_service = HealthService("datasets")
    recommendation_service = RecommendationService("datasets")
    pdf_generator = PDFReportGenerator("test_report.pdf")
    
    # Analyze a product
    print("\nSTEP 1: ANALYZING PRODUCT...")
    analysis = health_service.analyze_product(
        ingredients=["Sugar", "Palm Oil", "Refined Wheat Flour", "Artificial Colors", "Cocoa Solids"],
        nutritional_data={
            "sugar": "28g",
            "sodium": "450mg",
            "saturated_fat": "12g",
            "fiber": "2g",
            "protein": "3g"
        },
        product_name="Premium Chocolate Biscuit"
    )
    
    print(f"[OK] Analysis complete!")
    print(f"   Health Score: {analysis.get('health_score')}/10")
    print(f"   Overall Risk: {analysis.get('overall_risk')}")
    
    # Generate personalized recommendations
    print("\nSTEP 2: CREATING USER PROFILE AND RECOMMENDATIONS...")
    user_profile = recommendation_service.create_user_profile(
        age=42,
        dietary_restrictions=["gluten-free"],
        health_conditions=["diabetes", "hypertension"],
        allergies=["peanuts"],
        fitness_goals="weight_loss"
    )
    
    recommendations = recommendation_service.generate_personalized_recommendations(
        analysis,
        user_profile
    )
    
    print(f"[OK] Recommendations generated!")
    print(f"   Safe: {recommendations.get('safe_to_consume')}")
    print(f"   Frequency: {recommendations.get('frequency_suggestion')}")
    
    # Generate PDF
    print("\nSTEP 3: GENERATING PDF REPORT...")
    pdf_bytes = pdf_generator.generate_report(
        health_analysis=analysis,
        recommendations=recommendations,
        return_bytes=True
    )
    
    print(f"[OK] PDF generated successfully!")
    print(f"   File size: {len(pdf_bytes) / 1024:.2f} KB")
    
    # Save PDF
    with open("test_report.pdf", "wb") as f:
        f.write(pdf_bytes)
    
    print(f"   Saved to: test_report.pdf")
    
    return analysis, recommendations, pdf_bytes

def test_multiple_products():
    """Generate reports for multiple products for comparison."""
    
    print("\n" + "="*70)
    print("BONUS: GENERATING MULTIPLE PRODUCT REPORTS")
    print("="*70)
    
    health_service = HealthService("datasets")
    pdf_generator = PDFReportGenerator()
    
    products = [
        {
            "name": "Organic Granola Bar",
            "ingredients": ["Oats", "Honey", "Dark Cocoa", "Almonds", "Coconut Oil"],
            "nutrition": {"sugar": "12g", "sodium": "100mg", "saturated_fat": "3g"}
        },
        {
            "name": "Sugar Frosted Cereal",
            "ingredients": ["Sugar", "Refined Wheat Flour", "Corn Syrup", "Artificial Colors", "Salt"],
            "nutrition": {"sugar": "32g", "sodium": "500mg", "saturated_fat": "2g"}
        },
        {
            "name": "Whole Grain Bread",
            "ingredients": ["Whole Wheat Flour", "Water", "Salt", "Yeast"],
            "nutrition": {"sugar": "3g", "sodium": "200mg", "saturated_fat": "1g", "fiber": "4g"}
        }
    ]
    
    pdf_reports = []
    
    for idx, product in enumerate(products, 1):
        print(f"\nAnalyzing Product {idx}: {product['name']}...")
        
        analysis = health_service.analyze_product(
            ingredients=product["ingredients"],
            nutritional_data=product["nutrition"],
            product_name=product["name"]
        )
        
        # Generate PDF
        pdf_gen = PDFReportGenerator(f"report_{idx}_{product['name'].replace(' ', '_')}.pdf")
        pdf_bytes = pdf_gen.generate_report(
            health_analysis=analysis,
            return_bytes=True
        )
        
        # Save PDF
        filename = f"report_{idx}_{product['name'].replace(' ', '_')}.pdf"
        with open(filename, "wb") as f:
            f.write(pdf_bytes)
        
        pdf_reports.append({
            "product": product["name"],
            "score": analysis.get("health_score"),
            "filename": filename
        })
        
        print(f"   [OK] Score: {analysis.get('health_score')}/10 -> Saved to {filename}")
    
    # Print summary
    print("\n" + "-"*70)
    print("REPORT SUMMARY:")
    print("-"*70)
    
    for report in sorted(pdf_reports, key=lambda x: x["score"], reverse=True):
        score_bar = "█" * int(report["score"]) + "░" * (10 - int(report["score"]))
        print(f"{report['product']:<30} {report['score']:>3.1f}/10 [{score_bar}]")

def test_pdf_with_mock_ocr():
    """Test PDF with simulated OCR output."""
    
    print("\n" + "="*70)
    print("BONUS: PDF WITH SIMULATED OCR TEXT")
    print("="*70)
    
    health_service = HealthService("datasets")
    pdf_generator = PDFReportGenerator("report_with_ocr.pdf")
    
    # Simulate OCR output
    ocr_text = """
    CHOCO-BISCUIT
    INGREDIENTS: Sugar, Palm Oil, Refined Wheat Flour, Cocoa Powder, 
    Artificial Colors, Vanilla Extract, Salt, Baking Powder
    
    NUTRITION FACTS
    Per 100g: Energy 450 kcal, Total Fat 12g, Saturated Fat 8g,
    Carbohydrates 65g, Sugar 28g, Protein 4g, Sodium 450mg
    
    ALLERGENS: Contains Wheat, May contain Peanuts
    BEST BEFORE: 2027-12-31
    """
    
    print("\nSimulated OCR Output:")
    print(ocr_text[:200] + "...")
    
    analysis = health_service.analyze_product(
        ingredients=["Sugar", "Palm Oil", "Refined Wheat Flour", "Cocoa Powder", 
                    "Artificial Colors", "Vanilla Extract", "Salt"],
        nutritional_data={"sugar": "28g", "sodium": "450mg", "saturated_fat": "8g"},
        product_name="Choco-Biscuit"
    )
    
    # Generate PDF with OCR text
    pdf_bytes = pdf_generator.generate_report(
        health_analysis=analysis,
        ocr_text=ocr_text,
        return_bytes=True
    )
    
    # Save
    with open("report_with_ocr.pdf", "wb") as f:
        f.write(pdf_bytes)
    
    print(f"\n[OK] PDF with OCR generated!")
    print(f"   File: report_with_ocr.pdf")
    print(f"   Size: {len(pdf_bytes) / 1024:.2f} KB")

if __name__ == "__main__":
    try:
        # Test 1: Basic PDF generation
        test_pdf_generation()
        
        # Test 2: Multiple products
        test_multiple_products()
        
        # Test 3: PDF with OCR
        test_pdf_with_mock_ocr()
        
        print("\n" + "="*70)
        print("[SUCCESS] PHASE 10: ALL TESTS COMPLETED!")
        print("="*70)
        print("\nGenerated PDF Reports:")
        print("   - test_report.pdf")
        print("   - report_1_Organic_Granola_Bar.pdf")
        print("   - report_2_Sugar_Frosted_Cereal.pdf")
        print("   - report_3_Whole_Grain_Bread.pdf")
        print("   - report_with_ocr.pdf")
        print("\nKey Features:")
        print("   [x] Professional branding and layout")
        print("   [x] Health score visualization")
        print("   [x] Risk-categorized ingredients")
        print("   [x] Disease risk assessment")
        print("   [x] Personalized recommendations")
        print("   [x] OCR text integration")
        print("   [x] Downloadable PDF format")
        print("\nPerfect for:")
        print("   - Interview portfolios")
        print("   - Client presentations")
        print("   - Health reports")
        print("   - Compliance documentation")
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
