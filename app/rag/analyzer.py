from typing import List, Dict, Optional
from app.rag.retriever import IngredientRetriever
import json

class HealthAnalyzer:
    """Analyze ingredients and generate comprehensive health reports."""
    
    def __init__(self, datasets_path: str = "datasets"):
        """
        Initialize the health analyzer.
        
        Args:
            datasets_path: Path to the datasets folder
        """
        self.retriever = IngredientRetriever(datasets_path)
    
    def analyze_product(self, ingredients: List[str], 
                       nutritional_data: Dict = None,
                       product_name: str = "Unknown Product") -> Dict:
        """
        Perform comprehensive health analysis on a product.
        
        Args:
            ingredients: List of ingredients in the product
            nutritional_data: Optional nutritional information from the label
            product_name: Name of the product
            
        Returns:
            Comprehensive health analysis report
        """
        # Get risk assessment
        risk_assessment = self.retriever.assess_health_risk(ingredients)
        
        # Calculate health score
        health_score = self.retriever.calculate_health_score(ingredients, nutritional_data)
        
        # Get alternatives for high-risk ingredients
        alternatives = {}
        for high_risk_item in risk_assessment["high_risk_ingredients"]:
            ingredient = high_risk_item["ingredient"]
            alternatives[ingredient] = self.retriever.get_alternatives(ingredient)
        
        # Build detailed analysis
        analysis = []
        for ingredient, info in risk_assessment["ingredients_info"].items():
            if info.get("found"):
                alt_options = alternatives.get(ingredient, [])
                analysis.append({
                    "ingredient": ingredient,
                    "risk_level": info.get("risk", "Unknown"),
                    "description": info.get("description"),
                    "recommendation": info.get("recommendation"),
                    "healthier_alternatives": [alt["healthier_alternative"] for alt in alt_options]
                })
        
        # Generate overall recommendation
        overall_recommendation = self._generate_recommendation(
            health_score,
            risk_assessment,
            nutritional_data
        )
        
        # Build final report
        report = {
            "product_name": product_name,
            "health_score": health_score,
            "score_explanation": self._score_explanation(health_score),
            "high_risk_ingredients": [
                item["ingredient"] for item in risk_assessment["high_risk_ingredients"]
            ],
            "medium_risk_ingredients": [
                item["ingredient"] for item in risk_assessment["medium_risk_ingredients"]
            ],
            "low_risk_ingredients": [
                item["ingredient"] for item in risk_assessment["low_risk_ingredients"]
            ],
            "disease_risks": [
                {
                    "disease": disease,
                    "matching_ingredients": info["matching_ingredients"],
                    "recommendation": info["recommendation"]
                }
                for disease, info in risk_assessment["disease_risks"].items()
            ],
            "detailed_analysis": analysis,
            "overall_recommendation": overall_recommendation,
            "nutritional_concerns": self._assess_nutrition(nutritional_data) if nutritional_data else []
        }
        
        return report
    
    def _generate_recommendation(self, health_score: float, 
                                risk_assessment: Dict,
                                nutritional_data: Dict = None) -> str:
        """Generate an overall recommendation based on analysis."""
        if health_score >= 8.0:
            recommendation = "✅ This product is generally healthy. Continue with normal consumption."
        elif health_score >= 6.0:
            recommendation = "⚠️ This product has some health concerns. Consume occasionally or in moderation."
        elif health_score >= 4.0:
            recommendation = "⚠️⚠️ This product has significant health concerns. Consider healthier alternatives."
        else:
            recommendation = "❌ This product has substantial health risks. Avoid regular consumption."
        
        # Add specific warnings
        high_risk = risk_assessment["high_risk_ingredients"]
        if high_risk:
            ingredients_str = ", ".join([item["ingredient"] for item in high_risk])
            recommendation += f" Notable concerns: {ingredients_str}."
        
        disease_risks = risk_assessment["disease_risks"]
        if disease_risks:
            diseases_str = ", ".join(disease_risks.keys())
            recommendation += f" May increase risk of: {diseases_str}."
        
        return recommendation.strip()
    
    def _score_explanation(self, health_score: float) -> str:
        """Provide explanation for the health score."""
        if health_score >= 9.0:
            return "Excellent - Minimal health risks"
        elif health_score >= 7.0:
            return "Good - Low to moderate health risks"
        elif health_score >= 5.0:
            return "Fair - Moderate health concerns"
        elif health_score >= 3.0:
            return "Poor - Significant health concerns"
        else:
            return "Very Poor - Substantial health risks"
    
    def _assess_nutrition(self, nutritional_data: Dict) -> List[Dict]:
        """Assess nutritional concerns based on label data."""
        concerns = []
        
        # Check for common nutritional issues
        if nutritional_data:
            # Check sugar content
            sugar = nutritional_data.get("sugar", 0)
            if isinstance(sugar, str):
                try:
                    sugar = float(sugar.split("g")[0])
                except:
                    sugar = 0
            if sugar > 25:  # More than recommended daily intake
                concerns.append({
                    "nutrient": "Sugar",
                    "value": f"{sugar}g",
                    "concern": "High - Exceeds recommended daily intake"
                })
            
            # Check sodium content
            sodium = nutritional_data.get("sodium", 0)
            if isinstance(sodium, str):
                try:
                    sodium = float(sodium.split("mg")[0])
                except:
                    sodium = 0
            if sodium > 400:  # High for a single serving
                concerns.append({
                    "nutrient": "Sodium",
                    "value": f"{sodium}mg",
                    "concern": "High - May contribute to hypertension"
                })
            
            # Check saturated fat
            sat_fat = nutritional_data.get("saturated_fat", 0)
            if isinstance(sat_fat, str):
                try:
                    sat_fat = float(sat_fat.split("g")[0])
                except:
                    sat_fat = 0
            if sat_fat > 10:  # High for a single serving
                concerns.append({
                    "nutrient": "Saturated Fat",
                    "value": f"{sat_fat}g",
                    "concern": "High - May increase cholesterol"
                })
        
        return concerns
    
    def format_report(self, report: Dict) -> str:
        """Format the health report as a readable string."""
        output = []
        output.append(f"\n{'='*60}")
        output.append(f"NUTRIGUARD AI - HEALTH ANALYSIS REPORT")
        output.append(f"{'='*60}")
        output.append(f"\nProduct: {report['product_name']}")
        output.append(f"Health Score: {report['health_score']}/10 ({report['score_explanation']})")
        
        if report['high_risk_ingredients']:
            output.append(f"\n⚠️ HIGH RISK INGREDIENTS:")
            for ing in report['high_risk_ingredients']:
                output.append(f"   - {ing}")
        
        if report['medium_risk_ingredients']:
            output.append(f"\n⚠️ MEDIUM RISK INGREDIENTS:")
            for ing in report['medium_risk_ingredients']:
                output.append(f"   - {ing}")
        
        if report['disease_risks']:
            output.append(f"\n🏥 DISEASE RISKS:")
            for risk in report['disease_risks']:
                output.append(f"   - {risk['disease']}: {', '.join(risk['matching_ingredients'])}")
        
        if report['nutritional_concerns']:
            output.append(f"\n📊 NUTRITIONAL CONCERNS:")
            for concern in report['nutritional_concerns']:
                output.append(f"   - {concern['nutrient']}: {concern['value']} ({concern['concern']})")
        
        output.append(f"\n💡 OVERALL RECOMMENDATION:")
        output.append(f"{report['overall_recommendation']}")
        
        output.append(f"\n{'='*60}\n")
        
        return "\n".join(output)
    
    def get_json_report(self, report: Dict) -> str:
        """Return the health report as JSON string."""
        return json.dumps(report, indent=2)
