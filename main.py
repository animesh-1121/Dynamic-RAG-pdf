import os
import glob
from rag_core import LocalRAG

def main():
    print("==================================================")
    print("   Local Self-Verifying RAG System (No Vector DB) ")
    print("==================================================")
    
    # Initialize System
    rag = LocalRAG()
    
    # Load Documents
    sample_dir = os.path.join(os.getcwd(), 'sample_data')
    input_dir = input(f"Enter path to documents (default: {sample_dir}): ").strip()
    if not input_dir:
        input_dir = sample_dir
        
    files = glob.glob(os.path.join(input_dir, "*.txt")) + glob.glob(os.path.join(input_dir, "*.pdf"))
    
    if not files:
        print(f"No PDF or TXT files found in {input_dir}")
        return

    print(f"Found {len(files)} documents.")
    rag.ingest_documents(files)
    
    # Interaction Loop
    while True:
        print("\n" + "-"*50)
        query = input("Ask a question (or 'exit' to quit): ").strip()
        if query.lower() in ['exit', 'quit']:
            break
        
        if not query:
            continue
            
        print("\nProcessing...")
        result = rag.generate_answer(query)
        
        # Display Output
        print("\n" + "="*20 + " ANSWER " + "="*20)
        print(result['answer'])
        
        print("\n" + "="*20 + " METADATA " + "="*20)
        print(f"Confidence Score: {result['confidence']:.2f}%")
        print(f"Sources: {[s['source'] for s in result['sources']]}")
        
        print("\n" + "="*20 + " VERIFICATION " + "="*20)
        print(f"Status: {result['verification'].get('status', 'Unknown')}")
        print(f"Evidence Notes: {result['verification'].get('notes', 'N/A')}")
        
        # Print full evaluation for debugging/transparency if needed
        # print(f"\n[Raw Evaluation]\n{result['verification'].get('full_evaluation')}")

if __name__ == "__main__":
    main()
