#!/usr/bin/env python
"""
Phase 9 Integration Test: Complete workflow from OCR to personalized recommendations.

Flow:
1. Simulate OCR extraction
2. Search ingredients in knowledge base
3. Send to Gemini for analysis
4. Generate personalized recommendations
5. Format and display reports
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.services.health_service import HealthService
from app.services.recommendation_service import RecommendationService
from app.services.report_generator import ReportGenerator

def test_phase_9_workflow():
    """Test complete Phase 9 workflow."""
    
    print("\n" + "🥗"*35)
    print("PHASE 9: INTEGRATED RAG + GEMINI WORKFLOW TEST")
    print("🥗"*35)
    
    # Initialize services
    print("\n📌 Initializing services...")
    health_service = HealthService("datasets")
    recommendation_service = RecommendationService("datasets")
    report_generator = ReportGenerator()
    
    # Simulate OCR extraction (Step 1)
    print("\n" + "="*70)
    print("STEP 1: Simulate OCR Extraction")
    print("="*70)
    
    ocr_result = {
        "product_name": "Chocolate Biscuit",
        "ingredients": ["Sugar", "Palm Oil", "Refined Wheat Flour", "Artificial Colors", "Vanillin"],
        "nutritional_data": {
            "sugar": "28g",
            "sodium": "450mg",
            "saturated_fat": "12g",
            "fiber": "1g"
        }
    }
    
    print(f"\n📸 OCR Result:")
    print(f"   Product: {ocr_result['product_name']}")
    print(f"   Ingredients: {', '.join(ocr_result['ingredients'])}")
    print(f"   Nutrition (partial): {ocr_result['nutritional_data']}")
    
    # Step 2-3: Health Analysis (Search + Gemini)
    print("\n" + "="*70)
    print("STEP 2-3: Knowledge Base Search + Gemini Analysis")
    print("="*70)
    
    health_analysis = health_service.analyze_product(
        ingredients=ocr_result["ingredients"],
        nutritional_data=ocr_result["nutritional_data"],
        product_name=ocr_result["product_name"]
    )
    
    print("\n✅ Analysis Complete!")
    print(f"   Health Score: {health_analysis.get('health_score')}/10")
    print(f"   Overall Risk: {health_analysis.get('overall_risk')}")
    print(f"   High Risk Ingredients: {health_analysis.get('high_risk_ingredients')}")
    
    # Step 4: Generate Personalized Recommendations
    print("\n" + "="*70)
    print("STEP 4: Personalized Recommendations")
    print("="*70)
    
    # Create sample user profile
    user_profile = recommendation_service.create_user_profile(
        age=35,
        dietary_restrictions=["gluten-free"],
        health_conditions=["diabetes"],
        allergies=["peanuts"],
        fitness_goals="weight_loss"
    )
    
    print(f"\n👤 User Profile:")
    print(f"   Age: {user_profile['age']}")
    print(f"   Health Conditions: {user_profile['health_conditions']}")
    print(f"   Allergies: {user_profile['allergies']}")
    print(f"   Fitness Goal: {user_profile['fitness_goals']}")
    
    recommendations = recommendation_service.generate_personalized_recommendations(
        health_analysis,
        user_profile
    )
    
    print(f"\n✅ Recommendations Generated!")
    print(f"   Safe to Consume: {recommendations.get('safe_to_consume')}")
    print(f"   Frequency: {recommendations.get('frequency_suggestion')}")
    print(f"   Personalized Score: {recommendations.get('health_score_for_user')}/10")
    
    # Step 5: Generate Reports
    print("\n" + "="*70)
    print("STEP 5: Generate Formatted Reports")
    print("="*70)
    
    # Text Report
    text_report = report_generator.generate_text_report(health_analysis, recommendations)
    print("\n📄 TEXT REPORT:")
    print(text_report)
    
    # Summary Report
    summary = report_generator.generate_summary_report(health_analysis)
    print("\n📋 SUMMARY REPORT:")
    print(f"   Verdict: {summary['verdict']}")
    print(f"   High Risk: {summary['ingredient_summary']['high_risk']}")
    print(f"   Medium Risk: {summary['ingredient_summary']['medium_risk']}")
    print(f"   Low Risk: {summary['ingredient_summary']['low_risk']}")
    print(f"   Disease Risks: {summary['disease_risk_count']}")
    
    # JSON Report
    json_report = report_generator.generate_json_report(health_analysis, recommendations)
    print("\n📊 JSON REPORT (first 500 chars):")
    print(json_report[:500] + "...")
    
    print("\n" + "="*70)
    print("✅ PHASE 9 INTEGRATION TEST COMPLETED SUCCESSFULLY!")
    print("="*70)
    
    return {
        "ocr_result": ocr_result,
        "health_analysis": health_analysis,
        "recommendations": recommendations,
        "summary": summary
    }

def test_multiple_products():
    """Test analysis of multiple products for comparison."""
    
    print("\n\n" + "="*70)
    print("BONUS: COMPARING MULTIPLE PRODUCTS")
    print("="*70)
    
    health_service = HealthService("datasets")
    report_generator = ReportGenerator()
    
    # Product 1
    print("\n🔍 Analyzing Product 1: Organic Granola...")
    product1 = health_service.analyze_product(
        ingredients=["Oats", "Honey", "Dark Cocoa", "Almonds"],
        nutritional_data={"sugar": "12g", "sodium": "100mg", "saturated_fat": "3g"},
        product_name="Organic Granola Bar"
    )
    
    # Product 2
    print("\n🔍 Analyzing Product 2: Sugar Cereal...")
    product2 = health_service.analyze_product(
        ingredients=["Sugar", "Refined Wheat Flour", "Artificial Colors", "Salt"],
        nutritional_data={"sugar": "32g", "sodium": "500mg", "saturated_fat": "2g"},
        product_name="Sugar Coated Cereal"
    )
    
    # Product 3
    print("\n🔍 Analyzing Product 3: Chocolate Chip Cookie...")
    product3 = health_service.analyze_product(
        ingredients=["Refined Wheat Flour", "Sugar", "Palm Oil", "Vanilla Extract"],
        nutritional_data={"sugar": "20g", "sodium": "300mg", "saturated_fat": "8g"},
        product_name="Chocolate Chip Cookie"
    )
    
    # Generate comparison
    products = [product1, product2, product3]
    comparison = report_generator.generate_comparison_report(products)
    print(comparison)
    
    return products

if __name__ == "__main__":
    try:
        # Run Phase 9 workflow test
        results = test_phase_9_workflow()
        
        # Run comparison test
        products = test_multiple_products()
        
        print("\n" + "🥗"*35)
        print("✅ ALL PHASE 9 TESTS COMPLETED SUCCESSFULLY!")
        print("🥗"*35)
        print("\nThe system is now ready to:")
        print("  1. Extract ingredients from food labels (OCR)")
        print("  2. Search ingredients in knowledge base (RAG)")
        print("  3. Analyze with Gemini (AI)")
        print("  4. Generate personalized recommendations")
        print("  5. Produce formatted reports")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
