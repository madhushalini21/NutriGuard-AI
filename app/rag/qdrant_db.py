from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import List, Dict, Optional
import uuid

class QdrantVectorStore:
    """Manage ingredient embeddings in Qdrant vector database."""
    
    def __init__(self, collection_name: str = "nutrition_ingredients", 
                 embedding_dim: int = 384,
                 url: str = "http://localhost:6333"):
        """
        Initialize Qdrant vector store.
        
        Args:
            collection_name: Name of the collection
            embedding_dim: Dimension of embedding vectors
            url: Qdrant server URL
        """
        self.collection_name = collection_name
        self.embedding_dim = embedding_dim
        
        try:
            self.client = QdrantClient(url=url)
            print(f"✅ Connected to Qdrant at {url}")
        except Exception as e:
            print(f"⚠️ Could not connect to Qdrant server: {e}")
            print("Using in-memory client instead")
            self.client = QdrantClient(":memory:")
    
    def create_collection(self, force_recreate: bool = False) -> bool:
        """
        Create a collection for storing ingredient embeddings.
        
        Args:
            force_recreate: Whether to delete existing collection first
            
        Returns:
            True if successful, False otherwise
        """
        try:
            collections = self.client.get_collections()
            collection_exists = any(c.name == self.collection_name for c in collections.collections)
            
            if collection_exists and force_recreate:
                self.client.delete_collection(self.collection_name)
                print(f"🗑️ Deleted existing collection: {self.collection_name}")
            
            if not collection_exists or force_recreate:
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=self.embedding_dim, distance=Distance.COSINE),
                )
                print(f"✅ Created collection: {self.collection_name}")
            else:
                print(f"ℹ️ Collection already exists: {self.collection_name}")
            
            return True
        except Exception as e:
            print(f"❌ Error creating collection: {e}")
            return False
    
    def add_ingredients(self, ingredients: Dict[str, List[float]], 
                       metadata: Dict[str, Dict] = None) -> bool:
        """
        Add ingredient embeddings to the collection.
        
        Args:
            ingredients: Dictionary mapping ingredient name to embedding vector
            metadata: Optional metadata for each ingredient
            
        Returns:
            True if successful
        """
        try:
            points = []
            for idx, (ingredient_name, embedding) in enumerate(ingredients.items()):
                point_metadata = metadata.get(ingredient_name, {}) if metadata else {}
                point_metadata["ingredient"] = ingredient_name
                
                point = PointStruct(
                    id=idx + 1,
                    vector=embedding,
                    payload=point_metadata
                )
                points.append(point)
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            print(f"✅ Added {len(points)} ingredients to collection")
            return True
        except Exception as e:
            print(f"❌ Error adding ingredients: {e}")
            return False
    
    def search_similar(self, query_embedding: List[float], 
                       limit: int = 5) -> List[Dict]:
        """
        Search for similar ingredients based on embedding.
        
        Args:
            query_embedding: Query embedding vector
            limit: Maximum number of results to return
            
        Returns:
            List of matching ingredients with scores
        """
        try:
            # Try using search method (for remote Qdrant)
            try:
                results = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_embedding,
                    limit=limit,
                )
            except AttributeError:
                # Fallback for in-memory client or different API
                results = self.client.search_points(
                    collection_name=self.collection_name,
                    query_vector=query_embedding,
                    limit=limit,
                )
            
            matches = []
            for result in results:
                if hasattr(result, 'payload'):
                    payload = result.payload
                else:
                    payload = result.get('payload', {})
                
                matches.append({
                    "ingredient": payload.get("ingredient"),
                    "score": result.score if hasattr(result, 'score') else result.get('score', 0),
                    "metadata": payload
                })
            
            return matches
        except Exception as e:
            # Silently fail on search errors (likely ingredient not in DB)
            return []
    
    def get_ingredient(self, ingredient_name: str) -> Optional[Dict]:
        """
        Get embedding and metadata for a specific ingredient.
        
        Args:
            ingredient_name: Name of the ingredient
            
        Returns:
            Dictionary with ingredient info or None if not found
        """
        try:
            results = self.client.scroll(
                collection_name=self.collection_name,
                limit=1000,
            )
            
            for point in results[0]:
                if point.payload.get("ingredient", "").lower() == ingredient_name.lower():
                    return {
                        "id": point.id,
                        "ingredient": point.payload.get("ingredient"),
                        "metadata": point.payload
                    }
            
            return None
        except Exception as e:
            print(f"❌ Error getting ingredient: {e}")
            return None
    
    def collection_info(self) -> Optional[Dict]:
        """Get information about the collection."""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "name": info.name,
                "vectors_count": info.vectors_count,
                "status": info.status
            }
        except Exception as e:
            print(f"❌ Error getting collection info: {e}")
            return None
    
    def delete_collection(self) -> bool:
        """Delete the collection."""
        try:
            self.client.delete_collection(self.collection_name)
            print(f"🗑️ Deleted collection: {self.collection_name}")
            return True
        except Exception as e:
            print(f"❌ Error deleting collection: {e}")
            return False
