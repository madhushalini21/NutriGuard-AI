#!/usr/bin/env python
"""
Test script for the NutriGuard AI Knowledge Base System.
Demonstrates loading data, generating embeddings, and analyzing products.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

def test_data_loader():
    """Test the data loader module."""
    print("\n" + "="*60)
    print("TEST 1: Data Loader")
    print("="*60)
    
    from app.rag.loader import DataLoader
    
    loader = DataLoader("datasets")
    if loader.load_all():
        print("\n✅ All databases loaded successfully!")
        
        # Test ingredient lookup
        sugar_info = loader.get_ingredient_info("Sugar")
        print(f"\n📋 Sugar Info:")
        print(f"  Risk Level: {sugar_info.get('risk')}")
        print(f"  Description: {sugar_info.get('description')}")
        print(f"  Recommendation: {sugar_info.get('recommendation')}")
        print(f"  Alternative: {sugar_info.get('alternative')}")
        
        # Test disease risks
        ingredients = ["Sugar", "Palm Oil", "Artificial Colors"]
        risks = loader.get_disease_risks(ingredients)
        print(f"\n🏥 Disease Risks for {ingredients}:")
        for disease, info in risks.items():
            print(f"  - {disease}: {info['matching_ingredients']}")
        
        return True
    return False

def test_embeddings():
    """Test the embeddings module."""
    print("\n" + "="*60)
    print("TEST 2: Embeddings Generation")
    print("="*60)
    
    from app.rag.embeddings import EmbeddingGenerator
    
    generator = EmbeddingGenerator()
    print(f"\n✅ Embedding Model Loaded")
    print(f"  Embedding Dimension: {generator.get_embedding_dimension()}")
    
    # Test embedding a single ingredient
    sugar_embedding = generator.embed_text("Sugar")
    print(f"\n📝 Sugar Embedding (first 5 dimensions):")
    print(f"  {sugar_embedding[:5]}")
    
    # Test embedding multiple ingredients
    ingredients = ["Sugar", "Palm Oil", "Fiber"]
    embeddings = generator.embed_ingredients(ingredients)
    print(f"\n✅ Generated embeddings for {len(embeddings)} ingredients")
    
    return True

def test_retriever():
    """Test the ingredient retriever."""
    print("\n" + "="*60)
    print("TEST 3: Ingredient Retriever")
    print("="*60)
    
    from app.rag.retriever import IngredientRetriever
    
    retriever = IngredientRetriever("datasets")
    print("\n✅ Retriever initialized")
    
    # Test ingredient retrieval
    sugar_info = retriever.retrieve_ingredient_info("Sugar")
    print(f"\n📋 Retrieved Sugar Info:")
    print(f"  Found: {sugar_info.get('found')}")
    print(f"  Risk: {sugar_info.get('risk')}")
    
    # Test batch retrieval
    ingredients = ["Sugar", "Palm Oil", "Vanillin"]
    batch_info = retriever.retrieve_batch(ingredients)
    print(f"\n✅ Retrieved info for {len(batch_info)} ingredients")
    
    # Test health risk assessment
    assessment = retriever.assess_health_risk(ingredients)
    print(f"\n🏥 Health Risk Assessment:")
    print(f"  High Risk: {[item['ingredient'] for item in assessment['high_risk_ingredients']]}")
    print(f"  Medium Risk: {[item['ingredient'] for item in assessment['medium_risk_ingredients']]}")
    print(f"  Low Risk: {[item['ingredient'] for item in assessment['low_risk_ingredients']]}")
    
    # Test health score
    health_score = retriever.calculate_health_score(ingredients)
    print(f"\n📊 Health Score: {health_score}/10")
    
    return True

def test_analyzer():
    """Test the health analyzer."""
    print("\n" + "="*60)
    print("TEST 4: Health Analyzer")
    print("="*60)
    
    from app.rag.analyzer import HealthAnalyzer
    
    analyzer = HealthAnalyzer("datasets")
    print("\n✅ Analyzer initialized")
    
    # Test product analysis
    ingredients = ["Sugar", "Palm Oil", "Refined Wheat Flour", "Artificial Colors", "Cocoa Solids"]
    nutritional_data = {
        "sugar": "28g",
        "sodium": "450mg",
        "saturated_fat": "12g"
    }
    
    report = analyzer.analyze_product(
        ingredients=ingredients,
        nutritional_data=nutritional_data,
        product_name="Chocolate Cookie"
    )
    
    # Print formatted report
    print(analyzer.format_report(report))
    
    return True

def main():
    """Run all tests."""
    print("\n" + "🥗" * 30)
    print("NUTRIGUARD AI - KNOWLEDGE BASE SYSTEM TESTS")
    print("🥗" * 30)
    
    try:
        test_data_loader()
        test_embeddings()
        test_retriever()
        test_analyzer()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("\nThe nutrition knowledge base is ready to use!")
        print("The system can now:")
        print("  1. Load ingredient and nutrition databases")
        print("  2. Generate semantic embeddings for ingredients")
        print("  3. Retrieve ingredient information with semantic search")
        print("  4. Analyze products and generate health reports")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
