import pandas as pd
from pathlib import Path
from typing import Dict, List

class DataLoader:
    """Load and manage nutrition databases from CSV files."""
    
    def __init__(self, datasets_path: str = "datasets"):
        self.base_path = Path(datasets_path)
        self.ingredient_df = None
        self.nutrition_df = None
        self.diseases_df = None
        self.alternatives_df = None
        
    def load_all(self) -> bool:
        """Load all database CSV files."""
        try:
            self.ingredient_df = pd.read_csv(self.base_path / "ingredient_database.csv")
            self.nutrition_df = pd.read_csv(self.base_path / "nutrition_database.csv")
            self.diseases_df = pd.read_csv(self.base_path / "diseases_database.csv")
            self.alternatives_df = pd.read_csv(self.base_path / "alternatives_database.csv")
            print("✅ All databases loaded successfully")
            return True
        except Exception as e:
            print(f"❌ Error loading databases: {e}")
            return False
    
    def get_ingredient_info(self, ingredient: str) -> Dict:
        """Retrieve information about a specific ingredient."""
        if self.ingredient_df is None:
            return {}
        
        match = self.ingredient_df[
            self.ingredient_df['ingredient'].str.lower() == ingredient.lower()
        ]
        
        if match.empty:
            return {"ingredient": ingredient, "found": False}
        
        row = match.iloc[0]
        return {
            "ingredient": row['ingredient'],
            "found": True,
            "risk": row['risk'],
            "description": row['description'],
            "recommendation": row['recommendation'],
            "alternative": row['alternative']
        }
    
    def get_alternatives(self, ingredient: str) -> List[Dict]:
        """Get healthier alternatives for an ingredient."""
        if self.alternatives_df is None:
            return []
        
        matches = self.alternatives_df[
            self.alternatives_df['ingredient'].str.lower() == ingredient.lower()
        ]
        
        if matches.empty:
            return []
        
        results = []
        for _, row in matches.iterrows():
            results.append({
                "ingredient": row['ingredient'],
                "reason_to_avoid": row['reason_to_avoid'],
                "healthier_alternative": row['healthier_alternative'],
                "benefit": row['benefit']
            })
        
        return results
    
    def get_disease_risks(self, ingredients: List[str]) -> Dict:
        """Identify disease risks based on ingredients."""
        if self.diseases_df is None:
            return {}
        
        risks = {}
        ingredients_lower = [ing.lower() for ing in ingredients]
        
        for _, row in self.diseases_df.iterrows():
            disease = row['disease']
            risk_ingredients = [i.strip().lower() for i in str(row['risk_ingredients']).split(';')]
            
            matching_risks = [ing for ing in ingredients_lower if ing in risk_ingredients]
            if matching_risks:
                risks[disease] = {
                    "matching_ingredients": matching_risks,
                    "recommendation": row['dietary_recommendation']
                }
        
        return risks
    
    def get_nutrition_info(self, nutrient: str) -> Dict:
        """Get information about a specific nutrient."""
        if self.nutrition_df is None:
            return {}
        
        match = self.nutrition_df[
            self.nutrition_df['nutrient'].str.lower() == nutrient.lower()
        ]
        
        if match.empty:
            return {}
        
        row = match.iloc[0]
        return {
            "nutrient": row['nutrient'],
            "daily_value": row['daily_value'],
            "health_benefit": row['health_benefit'],
            "excessive_risk": row['excessive_risk'],
            "recommendation": row['recommendation']
        }
