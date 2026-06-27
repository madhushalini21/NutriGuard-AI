from typing import List, Dict, Optional
from app.rag.loader import DataLoader
from app.rag.embeddings import EmbeddingGenerator
from app.rag.qdrant_db import QdrantVectorStore

class IngredientRetriever:
    """Retrieve detailed information about ingredients using semantic search."""
    
    def __init__(self, datasets_path: str = "datasets"):
        """
        Initialize the retriever with data loader and embeddings.
        
        Args:
            datasets_path: Path to the datasets folder
        """
        self.loader = DataLoader(datasets_path)
        self.embeddings = EmbeddingGenerator()
        self.vectorstore = QdrantVectorStore(
            embedding_dim=self.embeddings.get_embedding_dimension()
        )
        
        # Load databases
        self.loader.load_all()
        self._initialize_vectorstore()
    
    def _initialize_vectorstore(self):
        """Initialize and populate the vector store with ingredient embeddings."""
        try:
            # Create collection
            self.vectorstore.create_collection(force_recreate=True)
            
            # Prepare ingredients and embeddings
            if self.loader.ingredient_df is not None:
                ingredients_list = self.loader.ingredient_df['ingredient'].tolist()
                ingredient_embeddings = self.embeddings.embed_ingredients(ingredients_list)
                
                # Prepare metadata
                metadata = {}
                for _, row in self.loader.ingredient_df.iterrows():
                    ingredient = row['ingredient']
                    metadata[ingredient] = {
                        "risk": row['risk'],
                        "description": row['description'],
                        "recommendation": row['recommendation'],
                        "alternative": row['alternative']
                    }
                
                # Add to vector store
                self.vectorstore.add_ingredients(ingredient_embeddings, metadata)
                print("✅ Vector store initialized with ingredient embeddings")
        except Exception as e:
            print(f"⚠️ Could not initialize vector store: {e}")
    
    def retrieve_ingredient_info(self, ingredient: str) -> Dict:
        """
        Retrieve comprehensive information about an ingredient.
        
        Args:
            ingredient: Name of the ingredient
            
        Returns:
            Dictionary with ingredient information
        """
        # Try exact match first
        info = self.loader.get_ingredient_info(ingredient)
        
        if not info.get("found", False):
            # Try semantic search
            query_embedding = self.embeddings.embed_text(ingredient)
            similar = self.vectorstore.search_similar(query_embedding.tolist(), limit=1)
            
            if similar:
                best_match = similar[0]
                info = self.loader.get_ingredient_info(best_match["ingredient"])
        
        return info
    
    def retrieve_batch(self, ingredients: List[str]) -> Dict[str, Dict]:
        """
        Retrieve information for multiple ingredients.
        
        Args:
            ingredients: List of ingredient names
            
        Returns:
            Dictionary mapping ingredient name to its information
        """
        results = {}
        for ingredient in ingredients:
            results[ingredient] = self.retrieve_ingredient_info(ingredient)
        return results
    
    def semantic_search(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Perform semantic search for ingredients based on description.
        
        Args:
            query: Search query (e.g., "causes heart disease", "good for bones")
            limit: Number of results to return
            
        Returns:
            List of matching ingredients with scores
        """
        query_embedding = self.embeddings.embed_text(query)
        matches = self.vectorstore.search_similar(query_embedding.tolist(), limit=limit)
        return matches
    
    def get_alternatives(self, ingredient: str) -> List[Dict]:
        """
        Get healthier alternatives for an ingredient.
        
        Args:
            ingredient: Name of the ingredient
            
        Returns:
            List of healthier alternatives
        """
        return self.loader.get_alternatives(ingredient)
    
    def assess_health_risk(self, ingredients: List[str]) -> Dict:
        """
        Assess health risks based on ingredients.
        
        Args:
            ingredients: List of ingredients in the product
            
        Returns:
            Dictionary with risk assessment and recommendations
        """
        risk_assessment = {
            "ingredients_info": self.retrieve_batch(ingredients),
            "disease_risks": self.loader.get_disease_risks(ingredients),
            "high_risk_ingredients": [],
            "medium_risk_ingredients": [],
            "low_risk_ingredients": []
        }
        
        # Categorize by risk level
        for ingredient, info in risk_assessment["ingredients_info"].items():
            if info.get("found"):
                risk_level = info.get("risk", "Low").lower()
                if "high" in risk_level:
                    risk_assessment["high_risk_ingredients"].append({
                        "ingredient": ingredient,
                        "reason": info.get("description")
                    })
                elif "medium" in risk_level:
                    risk_assessment["medium_risk_ingredients"].append({
                        "ingredient": ingredient,
                        "reason": info.get("description")
                    })
                else:
                    risk_assessment["low_risk_ingredients"].append({
                        "ingredient": ingredient,
                        "reason": info.get("description")
                    })
        
        return risk_assessment
    
    def calculate_health_score(self, ingredients: List[str], 
                              nutritional_data: Dict = None) -> float:
        """
        Calculate an overall health score for a product (0-10 scale).
        
        Args:
            ingredients: List of ingredients
            nutritional_data: Optional nutritional information
            
        Returns:
            Health score between 0 and 10
        """
        score = 10.0  # Start with perfect score
        
        assessment = self.assess_health_risk(ingredients)
        
        # Deduct points for high-risk ingredients
        high_risk_count = len(assessment["high_risk_ingredients"])
        medium_risk_count = len(assessment["medium_risk_ingredients"])
        
        score -= high_risk_count * 2.0  # 2 points per high-risk ingredient
        score -= medium_risk_count * 1.0  # 1 point per medium-risk ingredient
        
        # Deduct points for disease risks
        disease_count = len(assessment["disease_risks"])
        score -= disease_count * 0.5
        
        # Ensure score stays in valid range
        score = max(0.0, min(10.0, score))
        
        return round(score, 1)
