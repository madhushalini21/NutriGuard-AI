import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict
import os

class EmbeddingGenerator:
    """Generate embeddings for ingredients and nutrition data using Sentence Transformers."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding model.
        
        Args:
            model_name: Sentence transformer model to use
        """
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_embedding_dimension()
        
    def embed_text(self, text: str) -> np.ndarray:
        """
        Convert a single text string to embedding vector.
        
        Args:
            text: Input text to embed
            
        Returns:
            Embedding vector as numpy array
        """
        embedding = self.model.encode(text)
        return embedding
    
    def embed_ingredients(self, ingredients: List[str]) -> Dict[str, np.ndarray]:
        """
        Convert a list of ingredients to embedding vectors.
        
        Args:
            ingredients: List of ingredient names
            
        Returns:
            Dictionary mapping ingredient name to embedding vector
        """
        embeddings = {}
        for ingredient in ingredients:
            embeddings[ingredient] = self.embed_text(ingredient)
        return embeddings
    
    def embed_descriptions(self, descriptions: List[Dict]) -> Dict[str, np.ndarray]:
        """
        Convert ingredient descriptions to embeddings for semantic search.
        
        Args:
            descriptions: List of dicts with 'ingredient' and 'description' keys
            
        Returns:
            Dictionary mapping ingredient to embedding of its description
        """
        embeddings = {}
        for item in descriptions:
            text = f"{item.get('ingredient', '')}: {item.get('description', '')}"
            embeddings[item.get('ingredient', '')] = self.embed_text(text)
        return embeddings
    
    def similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score between -1 and 1
        """
        from sklearn.metrics.pairwise import cosine_similarity
        similarity = cosine_similarity([embedding1], [embedding2])[0][0]
        return similarity
    
    def find_similar(self, query_embedding: np.ndarray, 
                    candidate_embeddings: Dict[str, np.ndarray], 
                    top_k: int = 5) -> List[tuple]:
        """
        Find the most similar embeddings to a query.
        
        Args:
            query_embedding: Query embedding vector
            candidate_embeddings: Dictionary of candidate embeddings
            top_k: Number of top results to return
            
        Returns:
            List of tuples (ingredient_name, similarity_score) sorted by similarity
        """
        similarities = []
        for name, embedding in candidate_embeddings.items():
            sim = self.similarity(query_embedding, embedding)
            similarities.append((name, sim))
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embedding vectors."""
        return self.embedding_dim
