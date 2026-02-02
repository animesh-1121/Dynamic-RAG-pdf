# Technical Stack & Architecture Guide (For Judges)

## Project Overview
**Zero-Cost, Privacy-First, Self-Verifying RAG System**

This project solves the problem of privacy, cost, and hallucination in RAG systems by building a **fully local pipeline** that requires **no external API keys**, **no vector databases**, and runs on standard consumer hardware.

---

## 1. The Technology Stack (The "Why")

We chose a minimalist, dependency-free approach to prove that powerful AI apps don't need bloat.

| Component | Technology Used | Why we chose it (The Edge) |
| :--- | :--- | :--- |
| **Language** | **Python 3.10+** | The standard for AI. Allows rapid prototyping and vast library support. |
| **LLM Inference** | **GPT4All (Orca Mini 3B)** | **Runs on CPU**. No expensive GPUs needed. Free, open-source, and privacy-preserving. |
| **Embeddings** | **SentenceTransformers** (`all-MiniLM-L6-v2`) | State-of-the-Art for semantic search while being extremely lightweight (~80MB). |
| **Vector Storage** | **In-Memory (Numpy)** | **NO Vector DB** (Faiss/Chroma). For <10,000 docs, Numpy is faster, simpler, and requires 0 setup. |
| **Text Processing** | **PyPDF & Python StdLib** | Robust text extraction without heavy frameworks (LangChain). |

---

## 2. System Architecture (The "How")

The system follows a linear pipeline with a **Unique Feedback Loop**.

### Step 1: Ingestion & In-Memory Indexing
Instead of complex databases, we use raw compute power.
1.  **Load**: PDFs/Text files are stripped of formatting.
2.  **Chunk**: Sliding window approach (400 tokens) with overlap (50 tokens) ensures context isn't lost at boundaries.
3.  **Embed**: `SentenceTransformer` converts chunks to dense vectors (384 dimensions).
4.  **Store**: Vectors are stacked in a single `numpy.ndarray` for lightning-fast matrix operations.

### Step 2: Dynamic Retrieval
We don't just grab "Top 3". We use **Dynamic Top-K**:
*   **High Confidence (>0.8)**: Fetch only **3** chunks (Reduce noise).
*   **Medium Confidence**: Fetch **5** chunks.
*   **Low Confidence**: Fetch **8** chunks (Maximize context).
*   **Result**: Better answers, faster processing.

### Step 3: Generation (RAG)
We prompt the local LLM with the retrieved chunks.
> *Prompt Strategy*: "Use ONLY the provided context. Cite Chunk IDs."

---

## 3. The "X-Factor": Self-Verification Layer

Most RAG systems blindly trust the Model. We don't.
We implemented a **Post-Generation Critique Layer**.

**The Logic:**
1.  **Generate**: The LLM answers the user's question.
2.  **Verify**: We immediately call the LLM *again* with a different persona: *"You are a Strict Fact checker."*
3.  **Compare**: The Model compares its own *Answer* against the *Source Chunks*.
4.  **Output**: A structured status (**High/Medium/Low**) and a list of unsupported claims.

**Why this wins**:
*   It catches "hallucinations" where the model makes up info not in the text.
*   It provides transparency to the user (Evidence Notes).
*   It adds a layer of trust that standard RAGs lack.

---

## 4. Run Locally (Demo Instructions)

**Prerequisites**: Python installed.

1.  **Install**: `pip install -r requirements.txt`
2.  **Run**: `python main.py`
3.  **Automatic Setup**: The system auto-downloads the model (3GB) on first run. No API keys needed.

---

## Summary for Judges
*   **Constraint 1 (No Vector DB)**: Solved using Numpy operations.
*   **Constraint 2 (Free/Local)**: Solved using GPT4All + SentenceTransformers.
*   **Constraint 3 (Verification)**: Solved using a secondary LLM "Critique" pass.

**Result**: A robust, zero-cost Enterprise QA system prototype.
