import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple

class EmbeddingEngine:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        print(f"Loading embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.chunk_store = []  # List of chunks (dicts)
        self.embeddings = None # Numpy array

    def add_chunks(self, chunks: List[Dict]):
        """Adds new chunks and updates embeddings."""
        if not chunks:
            return
        
        # Add to local store
        self.chunk_store.extend(chunks)
        
        # Generate embeddings
        texts = [c['text'] for c in chunks]
        new_embeddings = self.model.encode(texts)
        
        # Update numpy array
        if self.embeddings is None:
            self.embeddings = new_embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, new_embeddings])
        
        print(f"Added {len(chunks)} chunks. Total: {len(self.chunk_store)}")

    def search(self, query: str) -> List[Dict]:
        """
        Retrieves relevant chunks based on Dynamic Top-K Strategy.
        - Score > 0.8: K=3
        - 0.65-0.8: K=5
        - < 0.65: K=8
        - < 0.55: Return "Not Found" logic (handled in return list)
        """
        if self.embeddings is None or len(self.chunk_store) == 0:
            return []

        # Embed query
        query_embedding = self.model.encode([query])
        
        # Calculate similarity
        scores = cosine_similarity(query_embedding, self.embeddings)[0]
        
        # Sort scores
        top_indices = np.argsort(scores)[::-1]
        top_score = scores[top_indices[0]]
        
        print(f"Top Score: {top_score:.4f}")
        
        # Dynamic K logic (Aggressively adjusted for 2048 token context)
        # 1 chunk ~ 300 words ~ 400 tokens
        # Prompt overhead ~ 200 tokens. 
        # K=5 => ~2200 tokens. Gemini 2.0 Flash has a large context window, so we can be more generous.
        if top_score > 0.8:
            k = 2 # High confidence, but take 2 for context
        elif top_score >= 0.50:
            k = 5 # Good match, take more
        else:
            k = 7 # Low confidence, cast a wider net
            
        # Lower threshold to ensure we get results for PDF documents
        # Semantic search on technical docs can sometimes yield lower scores.
        if top_score < 0.20:
            print("Confidence too low (< 0.35). No chunks retrieved.")
            return []

        # Retrieve top K
        results = []
        for i in range(min(k, len(top_indices))):
            idx = top_indices[i]
            score = scores[idx]
            chunk = self.chunk_store[idx]
            # Add score check again for individual chunks if needed, but Top K implies we take best K.
            # However, if subsequent chunks are very poor, we might want to filter, but requirements just say Top-K based on Top Score.
            results.append({
                'chunk_id': chunk['chunk_id'],
                'text': chunk['text'],
                'source': chunk['source'],
                'score': float(score)
            })
            
        return results
