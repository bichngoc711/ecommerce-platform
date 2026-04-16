 
import numpy as np
from typing import List, Dict, Tuple, Optional
from sentence_transformers import SentenceTransformer
import faiss
import pickle
import os
import json

class SemanticSearch:
    """Semantic Search using Sentence Transformers and FAISS"""
    
    def __init__(self):
        self.model = None
        self.index = None
        self.product_ids = []
        self.product_texts = []
        self.load_model()
    
    def load_model(self):
        """Load sentence transformer model and FAISS index"""
        try:
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            
            index_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/semantic_index.faiss')
            meta_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/semantic_meta.json')
            
            if os.path.exists(index_path):
                self.index = faiss.read_index(index_path)
            
            if os.path.exists(meta_path):
                with open(meta_path, 'r') as f:
                    meta = json.load(f)
                    self.product_ids = meta.get('product_ids', [])
                    self.product_texts = meta.get('product_texts', [])
        except Exception as e:
            print(f"Error loading semantic search model: {e}")
    
    def build_index(self, products: List[Dict]):
        """Build FAISS index from product data"""
        self.product_ids = []
        self.product_texts = []
        
        for product in products:
            text = self._build_product_text(product)
            self.product_ids.append(product['id'])
            self.product_texts.append(text)
        
        # Generate embeddings
        embeddings = self.model.encode(self.product_texts, show_progress_bar=True)
        
        # Build FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner Product (cosine similarity)
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)
        
        # Save index
        index_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/semantic_index.faiss')
        meta_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/semantic_meta.json')
        
        faiss.write_index(self.index, index_path)
        with open(meta_path, 'w') as f:
            json.dump({
                'product_ids': self.product_ids,
                'product_texts': self.product_texts
            }, f)
    
    def _build_product_text(self, product: Dict) -> str:
        """Build text representation for semantic search"""
        parts = []
        
        if product.get('name'):
            parts.append(product['name'])
        if product.get('description'):
            parts.append(product['description'])
        if product.get('category'):
            parts.append(product['category'])
        if product.get('brand'):
            parts.append(product['brand'])
        
        # Add attributes
        for key, value in product.get('attributes', {}).items():
            parts.append(f"{key}: {value}")
        
        return ' '.join(parts)
    
    def search(self, query: str, n: int = 20, 
               filters: Dict = None) -> List[Dict]:
        """Perform semantic search"""
        if not self.index or not self.model:
            return []
        
        # Encode query
        query_embedding = self.model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding, n * 2)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.product_ids):
                result = {
                    'product_id': self.product_ids[idx],
                    'score': float(score),
                    'text': self.product_texts[idx][:200]
                }
                
                # Apply filters
                if self._passes_filters(result, filters):
                    results.append(result)
        
        return results[:n]
    
    def _passes_filters(self, result: Dict, filters: Optional[Dict]) -> bool:
        """Check if result passes filters"""
        if not filters:
            return True
        
        # Apply filters logic here
        return True
    
    def get_similar_queries(self, query: str, n: int = 5) -> List[str]:
        """Get similar search queries (query expansion)"""
        # This would use a query embedding model
        return []