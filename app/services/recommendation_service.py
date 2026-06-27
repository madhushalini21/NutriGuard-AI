"""Recommendation service for personalized product suggestions."""

import json
import os
from typing import List, Dict, Optional
import google.generativeai as genai
from app.rag.retriever import IngredientRetriever

class RecommendationService:
    """Service for generating personalized product recommendations."""
    
    def __init__(self, datasets_path: str = "datasets"):
        """
        Initialize the recommendation service.
        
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
            return
        
        try:
            genai.configure(api_key=api_key)
            self.gemini_model = genai.GenerativeModel("gemini-pro")
        except Exception as e:
            print(f"⚠️ Could not initialize Gemini: {e}")
    
    def create_user_profile(self, 
                           age: int,
                           dietary_restrictions: List[str],
                           health_conditions: List[str],
                           allergies: List[str],
                           fitness_goals: str = "balanced") -> Dict:
        """
        Create a user health profile.
        
        Args:
            age: User age
            dietary_restrictions: List of dietary restrictions (vegan, gluten-free, etc.)
            health_conditions: List of health conditions (diabetes, hypertension, etc.)
            allergies: List of ingredient allergies
            fitness_goals: Fitness goal (weight_loss, muscle_gain, balanced, etc.)
            
        Returns:
            User profile dictionary
        """
        return {
            "age": age,
            "dietary_restrictions": dietary_restrictions,
            "health_conditions": health_conditions,
            "allergies": allergies,
            "fitness_goals": fitness_goals
        }
    
    def get_avoided_ingredients(self, user_profile: Dict) -> List[str]:
        """
        Get list of ingredients to avoid based on user profile.
        
        Args:
            user_profile: User health profile
            
        Returns:
            List of ingredients to avoid
        """
        avoided = []
        
        # Add allergens
        avoided.extend(user_profile.get("allergies", []))
        
        # Add ingredients based on health conditions
        health_conditions = user_profile.get("health_conditions", [])
        loader = self.retriever.loader
        
        if "diabetes" in [h.lower() for h in health_conditions]:
            avoided.extend(["Sugar", "Invert Syrup", "High Fructose Corn Syrup"])
        
        if "hypertension" in [h.lower() for h in health_conditions]:
            avoided.extend(["Salt", "Iodised Salt", "Sodium Nitrite"])
        
        if "heart disease" in [h.lower() for h in health_conditions]:
            avoided.extend(["Palm Oil", "Saturated Fat", "Trans Fat"])
        
        # Add ingredients based on dietary restrictions
        dietary = user_profile.get("dietary_restrictions", [])
        if "vegan" in [d.lower() for d in dietary]:
            avoided.extend(["Milk", "Eggs", "Dairy", "Whey"])
        
        if "gluten-free" in [d.lower() for d in dietary]:
            avoided.extend(["Wheat", "Barley", "Rye", "Refined Wheat Flour"])
        
        return list(set(avoided))  # Remove duplicates
    
    def recommend_alternatives(self, 
                              product_analysis: Dict,
                              user_profile: Dict,
                              limit: int = 5) -> List[Dict]:
        """
        Generate personalized product recommendations.
        
        Args:
            product_analysis: Analysis result from HealthService
            user_profile: User health profile
            limit: Maximum number of recommendations
            
        Returns:
            List of recommended products
        """
        avoided_ingredients = self.get_avoided_ingredients(user_profile)
        
        recommendations = []
        
        # Extract high and medium risk ingredients from analysis
        high_risk = product_analysis.get("high_risk_ingredients", [])
        medium_risk = product_analysis.get("medium_risk_ingredients", [])
        
        # Get alternatives for each high-risk ingredient
        for ingredient in high_risk:
            alternatives = self.retriever.get_alternatives(ingredient)
            for alt in alternatives:
                alt_ingredient = alt.get("healthier_alternative", "")
                if alt_ingredient not in avoided_ingredients:
                    recommendations.append({
                        "risky_ingredient": ingredient,
                        "healthier_alternative": alt_ingredient,
                        "reason": alt.get("benefit"),
                        "priority": "high"
                    })
        
        # Get alternatives for medium-risk ingredients
        for ingredient in medium_risk:
            alternatives = self.retriever.get_alternatives(ingredient)
            for alt in alternatives:
                alt_ingredient = alt.get("healthier_alternative", "")
                if alt_ingredient not in avoided_ingredients:
                    recommendations.append({
                        "risky_ingredient": ingredient,
                        "healthier_alternative": alt_ingredient,
                        "reason": alt.get("benefit"),
                        "priority": "medium"
                    })
        
        return recommendations[:limit]
    
    def generate_personalized_recommendations(self,
                                            product_analysis: Dict,
                                            user_profile: Dict) -> Dict:
        """
        Generate comprehensive personalized recommendations using Gemini.
        
        Args:
            product_analysis: Analysis from HealthService
            user_profile: User health profile
            
        Returns:
            Personalized recommendations
        """
        if not self.gemini_model:
            return self._fallback_recommendations(product_analysis, user_profile)
        
        prompt = f"""You are an expert nutritionist providing personalized recommendations.

User Profile:
- Age: {user_profile.get('age')}
- Fitness Goal: {user_profile.get('fitness_goals')}
- Dietary Restrictions: {', '.join(user_profile.get('dietary_restrictions', []))}
- Health Conditions: {', '.join(user_profile.get('health_conditions', []))}
- Allergies: {', '.join(user_profile.get('allergies', []))}

Current Product Analysis:
{json.dumps(product_analysis, indent=2)}

Based on the user profile and product analysis, provide personalized recommendations in the following JSON format:

{{
    "personalized_recommendation": "<recommendation tailored to user profile>",
    "safe_to_consume": <true/false>,
    "frequency_suggestion": "<daily/weekly/monthly/avoid>",
    "health_score_for_user": <score adjusted for user profile>,
    "specific_concerns_for_user": [<list of concerns specific to this user>],
    "modifications_to_improve": [<ways to modify consumption to make it safer>],
    "similar_healthier_products": [<list of similar products that would be better>],
    "when_to_consume": "<best time to consume this product if safe>",
    "portion_recommendation": "<suggested serving size for this user>"
}}

Return ONLY valid JSON, no additional text."""

        try:
            response = self.gemini_model.generate_content(prompt)
            response_text = response.text.strip()
            
            try:
                recommendations = json.loads(response_text)
                return recommendations
            except json.JSONDecodeError:
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
                else:
                    return self._fallback_recommendations(product_analysis, user_profile)
        
        except Exception as e:
            print(f"⚠️ Error generating recommendations: {e}")
            return self._fallback_recommendations(product_analysis, user_profile)
    
    def _fallback_recommendations(self, product_analysis: Dict, 
                                  user_profile: Dict) -> Dict:
        """Fallback recommendations when Gemini is unavailable."""
        health_score = product_analysis.get("health_score", 5)
        
        if health_score < 4:
            safe = False
            frequency = "avoid"
            recommendation = "This product is not recommended for your health profile."
        elif health_score < 6:
            safe = True
            frequency = "monthly"
            recommendation = "Consume occasionally in small portions."
        else:
            safe = True
            frequency = "weekly"
            recommendation = "Relatively safe to consume, but maintain moderate portions."
        
        return {
            "personalized_recommendation": recommendation,
            "safe_to_consume": safe,
            "frequency_suggestion": frequency,
            "health_score_for_user": round(health_score * 0.9, 1),
            "specific_concerns_for_user": product_analysis.get("key_concerns", []),
            "modifications_to_improve": ["Choose products with fewer artificial ingredients"],
            "similar_healthier_products": product_analysis.get("better_alternatives", []),
            "when_to_consume": "With meals to slow sugar absorption" if "sugar" in str(product_analysis).lower() else "Anytime",
            "portion_recommendation": "Limit to one serving per occasion"
        }
