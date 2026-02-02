import os
from gpt4all import GPT4All
from typing import List, Dict
from embeddings import EmbeddingEngine
from utils import process_document

class LocalRAG:
    def __init__(self, model_name: str = "Meta-Llama-3-8B-Instruct.Q4_0.gguf"):
        print(f"Initializing RAG with Local LLM ({model_name})...")
        print("NOTE: On first run, this will download the model (~4GB).")
        
        try:
            self.model = GPT4All(model_name)
        except Exception as e:
            print(f"Error loading model: {e}")
            raise e
            
        self.engine = EmbeddingEngine()
        self.files_processed = []

    def ingest_documents(self, file_paths: List[str]):
        """
        Loads, chunks, and indexes documents.
        """
        all_chunks = []
        for path in file_paths:
            print(f"Processing: {path}")
            chunks = process_document(path)
            all_chunks.extend(chunks)
            self.files_processed.append(os.path.basename(path))
            
        self.engine.add_chunks(all_chunks)
        print(f"Ingestion complete. Total chunks indexed: {len(self.engine.chunk_store)}")

    def generate_answer(self, query: str) -> Dict:
        """
        Full RAG pipeline: Retrieve -> Generate -> Verify
        """
        # 1. Retrieve
        retrieved_chunks = self.engine.search(query)
        if not retrieved_chunks:
            return {
                "answer": "Not Found",
                "confidence": 0,
                "verification": {"status": "N/A", "notes": "No relevant documents found."},
                "sources": []
            }

        # 2. Prepare Context
        context_text = "\n\n".join(
            [f"[Chunk {c['chunk_id']}] (Source: {c['source']}):\n{c['text']}" for c in retrieved_chunks]
        )
        
        # 3. Generate Answer
        print("Generating answer with Local LLM...")
        prompt = f"""
        You are a helpful assistant. Use ONLY the provided context to answer the question.
        If the answer is not in the context, say "Not Found".
        
        Context:
        {context_text}

        Question:
        {query}
        """
        
        try:
            # max_tokens=1000 to prevent infinite loops, temp=0.7 for reasonable creativity
            answer = self.model.generate(prompt, max_tokens=1000, temp=0.7).strip()
        except Exception as e:
            answer = f"Error generating answer: {e}"
        
        # 4. Verification Layer
        print("Verifying answer...")
        verification = self.verify_answer(query, answer, context_text)
        
        return {
            "answer": answer,
            "confidence": retrieved_chunks[0]['score'] * 100 if retrieved_chunks else 0,
            "verification": verification,
            "sources": [{"id": c['chunk_id'], "source": c['source'], "text": c['text']} for c in retrieved_chunks]
        }

    def verify_answer(self, query: str, answer: str, context: str) -> Dict:
        """
        Self-Verification Layer: Checks if the generated answer is supported by context.
        """
        verify_prompt = f"""
        You are a strict fact-checker. 
        Analyze the Answer based ONLY on the Context provided.
        
        1. Reasoning: Explain your thought process. Does the context strictly support the answer?
        2. Status: IS the answer supported? (Supported/Partially Supported/Unsupported)
        3. Evidence Notes: Briefly explain why.

        Context:
        {context}

        Question:
        {query}

        Answer:
        {answer}
        
        Output format:
        Reasoning: [Explanation]
        Status: [Supported/Partially Supported/Unsupported]
        Evidence Notes: [Notes]
        """
        
        try:
            evaluation = self.model.generate(verify_prompt, max_tokens=500, temp=0.1).strip()
        except Exception as e:
            evaluation = f"Error verifying: {e}"
        
        # Robust parsing
        lines = evaluation.split('\n')
        status = "Unknown"
        notes = "No notes provided."
        reasoning = ""
        
        for line in lines:
            line = line.strip()
            if line.startswith("Status:"):
                status = line.split(":", 1)[1].strip()
            elif line.startswith("Evidence Notes:") or line.startswith("Notes:"):
                notes = line.split(":", 1)[1].strip()
            elif line.startswith("Reasoning:"):
                reasoning = line.split(":", 1)[1].strip()
        
        return {
            "status": status,
            "notes": notes,
            "reasoning": reasoning,
            "full_evaluation": evaluation
        }
