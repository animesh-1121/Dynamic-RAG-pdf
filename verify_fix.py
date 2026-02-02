
import os
import glob
from rag_core import LocalRAG

def test_rag():
    print("Initializing RAG for verification...")
    rag = LocalRAG()
    
    # Load sample data if available
    sample_dir = os.path.join(os.getcwd(), 'sample_data')
    files = glob.glob(os.path.join(sample_dir, "*.txt")) + glob.glob(os.path.join(sample_dir, "*.pdf"))
    
    if not files:
        print(f"No files found in {sample_dir}. Creating a dummy file.")
        if not os.path.exists(sample_dir):
            os.makedirs(sample_dir)
        dummy_path = os.path.join(sample_dir, "test.txt")
        with open(dummy_path, "w") as f:
            f.write("The capital of France is Paris. It is known for the Eiffel Tower.")
        files = [dummy_path]

    rag.ingest_documents(files)
    
    print("\nRunning test query...")
    # Use a relevant query if using sample data, or a generic one
    query = "What is the capital of France?" if "test.txt" in files[0] else "Summarize the document."
    if "apollo" in files[0].lower():
         query = "Who was the commander of Apollo 11?"

    result = rag.generate_answer(query)
    
    with open("verify_output.txt", "w") as f:
        f.write(f"Query: {query}\n")
        f.write(f"Answer: {result['answer']}\n")
        f.write(f"Confidence: {result['confidence']:.2f}%\n")
        f.write(f"Verification Status: {result['verification']['status']}\n")
        f.write(f"Reasoning: {result['verification'].get('reasoning', 'N/A')}\n")
        f.write(f"Full Eval: {result['verification'].get('full_evaluation', 'N/A')}\n")

if __name__ == "__main__":
    test_rag()
