"""Health analysis service that integrates RAG with Gemini API."""

import json
import os
from typing import List, Dict, Optional
import google.generativeai as genai
from app.rag.retriever import IngredientRetriever

class HealthService:
    """Service for comprehensive health analysis using RAG and Gemini."""
    
    def __init__(self, datasets_path: str = "datasets"):
        """
        Initialize the health service.
        
        Args:
            datasets_path: Path to the datasets folder
        """
        self.retriever = IngredientRetriever(datasets_path)
        self.gemini_model = None
        self._initialize_gemini()
    
    def _initialize_gemini(self):
        """Initialize Gemini API."""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("⚠️ Warning: GOOGLE_API_KEY not set in environment")
            return
        
        try:
            genai.configure(api_key=api_key)
            self.gemini_model = genai.GenerativeModel("gemini-pro")
            print("✅ Gemini API initialized")
        except Exception as e:
            print(f"⚠️ Could not initialize Gemini: {e}")
    
    def search_ingredients(self, ingredients: List[str]) -> Dict[str, Dict]:
        """
        Search for each ingredient in the RAG system.
        
        Args:
            ingredients: List of ingredient names to search
            
        Returns:
            Dictionary mapping ingredient to its information
        """
        print(f"\n🔍 Searching {len(ingredients)} ingredients in knowledge base...")
        
        results = {}
        for ingredient in ingredients:
            info = self.retriever.retrieve_ingredient_info(ingredient)
            
            if info.get("found"):
                results[ingredient] = {
                    "ingredient": ingredient,
                    "risk": info.get("risk"),
                    "description": info.get("description"),
                    "recommendation": info.get("recommendation"),
                    "alternative": info.get("alternative")
                }
                print(f"  ✅ {ingredient}: {info.get('risk')} risk")
            else:
                results[ingredient] = {
                    "ingredient": ingredient,
                    "risk": "Unknown",
                    "description": "Ingredient not found in knowledge base",
                    "recommendation": "Consume in moderation",
                    "alternative": "N/A"
                }
                print(f"  ⚠️ {ingredient}: Unknown")
        
        return results
    
    def prepare_context(self, ingredient_data: Dict[str, Dict]) -> str:
        """
        Prepare context for Gemini prompt.
        
        Args:
            ingredient_data: Dictionary of ingredient information
            
        Returns:
            Formatted string of ingredient data
        """
        context = "Retrieved Ingredient Data:\n\n"
        
        for ingredient, info in ingredient_data.items():
            context += f"• {ingredient}\n"
            context += f"  - Risk Level: {info.get('risk')}\n"
            context += f"  - Description: {info.get('description')}\n"
            context += f"  - Recommendation: {info.get('recommendation')}\n"
            context += f"  - Alternative: {info.get('alternative')}\n\n"
        
        return context
    
    def call_gemini(self, context: str, 
                   nutritional_data: Optional[Dict] = None,
                   product_name: str = "Unknown Product") -> Dict:
        """
        Send context to Gemini for analysis.
        
        Args:
            context: Prepared ingredient context
            nutritional_data: Optional nutritional information from label
            product_name: Name of the product
            
        Returns:
            Gemini's analysis as dictionary
        """
        if not self.gemini_model:
            print("⚠️ Gemini API not available, using fallback analysis")
            return self._fallback_analysis(context)
        
        prompt = f"""You are an expert nutritionist and food safety specialist.

Analyze the following food product based on the retrieved ingredient information:

Product Name: {product_name}

{context}

Nutritional Data (if available):
{json.dumps(nutritional_data, indent=2) if nutritional_data else "Not provided"}

Based on this information, provide a comprehensive analysis in the following JSON format:

{{
    "health_score": <float between 0-10>,
    "score_explanation": "<brief explanation of the score>",
    "overall_risk": "<Low/Medium/High>",
    "high_risk_ingredients": [<list of high-risk ingredients>],
    "medium_risk_ingredients": [<list of medium-risk ingredients>],
    "low_risk_ingredients": [<list of low-risk ingredients>],
    "disease_risks": [
        {{
            "disease": "<disease name>",
            "risk_level": "<Low/Medium/High>",
            "reason": "<brief explanation>"
        }}
    ],
    "recommendation": "<specific recommendation for consumption>",
    "better_alternatives": [<list of healthier product suggestions>],
    "key_concerns": [<list of main health concerns>],
    "positive_aspects": [<list of positive qualities if any>]
}}

Return ONLY valid JSON, no additional text."""

        try:
            response = self.gemini_model.generate_content(prompt)
            
            # Extract JSON from response
            response_text = response.text.strip()
            
            # Try to parse JSON
            try:
                analysis = json.loads(response_text)
                print("✅ Gemini analysis completed successfully")
                return analysis
            except json.JSONDecodeError:
                # Try to extract JSON from response if it contains extra text
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    analysis = json.loads(json_match.group())
                    print("✅ Gemini analysis completed (extracted JSON)")
                    return analysis
                else:
                    print("⚠️ Could not parse Gemini response, using fallback")
                    return self._fallback_analysis(context)
        
        except Exception as e:
            print(f"⚠️ Gemini API error: {e}, using fallback analysis")
            return self._fallback_analysis(context)
    
    def _fallback_analysis(self, context: str) -> Dict:
        """
        Fallback analysis when Gemini is unavailable.
        Uses local logic to generate scores.
        """
        # Parse context to extract risk levels
        high_risk = []
        medium_risk = []
        low_risk = []
        
        lines = context.split('\n')
        current_ingredient = None
        
        for line in lines:
            if '•' in line:
                current_ingredient = line.replace('•', '').strip()
            elif 'Risk Level:' in line:
                risk_level = line.split('Risk Level:')[1].strip()
                if current_ingredient:
                    if 'High' in risk_level:
                        high_risk.append(current_ingredient)
                    elif 'Medium' in risk_level:
                        medium_risk.append(current_ingredient)
                    elif 'Low' in risk_level:
                        low_risk.append(current_ingredient)
        
        # Calculate fallback health score
        score = 10.0
        score -= len(high_risk) * 2.5
        score -= len(medium_risk) * 1.0
        score = max(0.0, min(10.0, score))
        
        return {
            "health_score": round(score, 1),
            "score_explanation": "Based on ingredient analysis (Gemini unavailable)",
            "overall_risk": "High" if score < 4 else "Medium" if score < 7 else "Low",
            "high_risk_ingredients": high_risk,
            "medium_risk_ingredients": medium_risk,
            "low_risk_ingredients": low_risk,
            "disease_risks": [],
            "recommendation": f"Product contains {len(high_risk)} high-risk ingredients. Consume cautiously.",
            "better_alternatives": ["Consider products with fewer high-risk ingredients"],
            "key_concerns": [f"Contains {len(high_risk)} high-risk and {len(medium_risk)} medium-risk ingredients"],
            "positive_aspects": low_risk if low_risk else ["None identified"]
        }
    
    def analyze_product(self, ingredients: List[str],
                       nutritional_data: Optional[Dict] = None,
                       product_name: str = "Unknown Product") -> Dict:
        """
        Complete product analysis workflow.
        
        Args:
            ingredients: List of ingredients
            nutritional_data: Optional nutritional info
            product_name: Product name
            
        Returns:
            Complete analysis report
        """
        print(f"\n{'='*60}")
        print(f"🔬 ANALYZING: {product_name}")
        print(f"{'='*60}")
        
        # Step 1: Search ingredients
        ingredient_data = self.search_ingredients(ingredients)
        
        # Step 2: Prepare context
        context = self.prepare_context(ingredient_data)
        
        # Step 3: Send to Gemini
        analysis = self.call_gemini(context, nutritional_data, product_name)
        
        # Add metadata
        analysis["product_name"] = product_name
        analysis["analyzed_ingredients"] = ingredients
        analysis["total_ingredients"] = len(ingredients)
        
        return analysis
