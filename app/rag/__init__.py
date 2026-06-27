"""RAG (Retrieval-Augmented Generation) module for NutriGuard AI.

This module provides:
- Data loading from CSV databases
- Embedding generation using Sentence Transformers
- Vector storage in Qdrant
- Semantic search and retrieval
- Health analysis and scoring
"""

from app.rag.loader import DataLoader
from app.rag.embeddings import EmbeddingGenerator
from app.rag.qdrant_db import QdrantVectorStore
from app.rag.retriever import IngredientRetriever
from app.rag.analyzer import HealthAnalyzer

__all__ = [
    "DataLoader",
    "EmbeddingGenerator",
    "QdrantVectorStore",
    "IngredientRetriever",
    "HealthAnalyzer"
]
