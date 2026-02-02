import os
import shutil
from unittest.mock import MagicMock, patch

# Patch GPT4All before importing LocalRAG to prevent constructor execution
with patch('rag_core.GPT4All') as MockGPT4All:
    from rag_core import LocalRAG

    def test_pipeline():
        print("Testing RAG Pipeline Document Ingestion and Retrieval Logic...")
        
        # Configure Mock
        mock_llm_instance = MockGPT4All.return_value
        mock_llm_instance.generate.return_value = "Mocked Answer: Neil Armstrong and Buzz Aldrin landed on the moon."
        
        # Initialize RAG (MockGPT4All will be used)
        rag = LocalRAG(model_name="dummy")
        
        # Create dummy file
        if not os.path.exists('sample_test.txt'):
            with open('sample_test.txt', 'w') as f:
                f.write("Neil Armstrong was the first person to walk on the Moon in 1969. The mission was Apollo 11.")
        
        # Test Ingestion
        print("\n1. Ingesting Document...")
        rag.ingest_documents(['sample_test.txt'])
        
        if len(rag.engine.chunk_store) > 0:
            print(f"SUCCESS: Ingested {len(rag.engine.chunk_store)} chunks.")
        else:
            print("FAIL: No chunks ingested.")
            return

        # Test Retrieval
        query = "Who walked on the moon?"
        print(f"\n2. Testing Retrieval for query: '{query}'")
        # Note: EmbeddingEngine is real, so retrieval logic is real!
        # It relies on SentenceTransformer which is also real (and will download model if needed).
        # SentenceTransformer 'all-MiniLM-L6-v2' is small (~80MB).
        
        try:
            results = rag.engine.search(query)
        except Exception as e:
            print(f"Retrieval Error (Model likely missing/downloading): {e}")
            results = []

        if results:
            print(f"SUCCESS: Retrieved {len(results)} chunks.")
            print(f"Top Score: {results[0]['score']}")
            print(f"Top Text: {results[0]['text']}")
        else:
            print("FAIL or Model Download Issue: No retrieval results.")
            # Verify embeddings were created
            if rag.engine.embeddings is not None:
                print(f"Embeddings shape: {rag.engine.embeddings.shape}")
            else:
                print("Embeddings were not created.")

        # Test Generation Flow
        print("\n3. Testing Answer Generation Flow...")
        response = rag.generate_answer(query)
        
        print("Answer:", response['answer'])
        print(f"Verification Status: {response['verification']['status']}")
        
        if "Mocked Answer" in response['answer']:
            print("SUCCESS: Pipeline connected to LLM generation.")
        else:
            print("FAIL: Unexpected answer format.")

        # Cleanup
        if os.path.exists('sample_test.txt'):
            os.remove('sample_test.txt')

    if __name__ == "__main__":
        test_pipeline()
