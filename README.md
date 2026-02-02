# Local Self-Verifying RAG System

A fully local, privacy-focused Document Question Answering system using Retrieval-Augmented Generation (RAG). It features **In-Memory Embeddings** (no vector DB required) and a unique **Self-Verification Layer** to reduce hallucinations.

## Features

- **Local & Free**: Uses `SentenceTransformers` for embeddings and `GPT4All` for LLM inference (CPU-friendly).
- **No Vector DB**: embeddings are stored in-memory using Dictionary/Numpy, making it lightweight.
- **Dynamic Retrieval**: Adjusts the number of retrieved chunks (Top-K) based on similarity scores.
- **Self-Verification**: An additional LLM pass checks if the generated answer is supported by the context.

## Requirements

- Python 3.8+
- 4GB+ RAM (8GB+ recommended for LLM)
- Internet connection (first run only) to download models (~3GB for LLM, ~80MB for Embeddings).

## Setup

1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Run the Main Application**:
    ```bash
    python main.py
    ```

2.  **Ingest Documents**:
    - By default, it looks in `sample_data/`.
    - You can provide a path to a folder containing `.pdf` or `.txt` files.

3.  **Ask Questions**:
    - Type your question in the prompt.
    - View the Answer, Confidence Score, Sources, and Verification Status.

## Project Structure

- `main.py`: CLI Entry point.
- `rag_core.py`: Main system logic (Ingestion, Generation, Verification).
- `embeddings.py`: Embedding engine and retrieval logic.
- `utils.py`: PDF/Text loading and chunking helpers.
- `sample_data/`: Contains sample testing documents.

## Verification Logic

The system uses a unique logic where the LLM evaluates its own answer:
1.  **Retrieve** relevant text chunks.
2.  **Generate** an answer citing chunk IDs.
3.  **Verify**: The LLM acts as a "Strict Fact-Checker" to compare the Answer against the Context and assigns a Status (High/Medium/Low).

## Notes

- First run will download `Meta-Llama-3-8B-Instruct.Q4_0.gguf` automatically to the local cache.
- To use a different model, modify `rag_core.py`.
