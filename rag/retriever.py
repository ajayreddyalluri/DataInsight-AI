
import numpy as np
from sentence_transformers import SentenceTransformer

from rag.vector_store import search_documents


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

MODEL_NAME = "intfloat/e5-small-v2"
DEFAULT_TOP_K = 3

print("Loading E5 retrieval embedding model...")

model = SentenceTransformer(
    MODEL_NAME,
    device="cpu"
)

print("E5 retrieval model loaded successfully.")


# --------------------------------------------------
# 2. CONVERT QUESTION INTO E5 EMBEDDING
# --------------------------------------------------

def generate_query_embedding(query):

    if not isinstance(query, str):
        raise TypeError("Query must be a string.")

    query = query.strip()

    if not query:
        raise ValueError("Query cannot be empty.")

    # E5 requires the query prefix.
    formatted_query = "query: " + query

    embedding = model.encode(
        formatted_query,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    # Ensure FAISS receives float32 data.
    embedding = np.asarray(
        embedding,
        dtype=np.float32
    )

    if embedding.shape != (384,):
        raise ValueError(
            f"Expected embedding shape (384,), got {embedding.shape}"
        )

    return embedding


# --------------------------------------------------
# 3. RETRIEVE RELEVANT DOCUMENTS
# --------------------------------------------------

def retrieve_documents(query, top_k=DEFAULT_TOP_K):

    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
        raise ValueError("top_k must be a positive integer.")

    print("\nSearching relevant documents...")

    query_embedding = generate_query_embedding(query)

    results = search_documents(
        query_embedding=query_embedding,
        top_k=top_k
    )

    print(f"Documents retrieved: {len(results)}")

    return results


# --------------------------------------------------
# 4. DISPLAY RETRIEVED DOCUMENTS
# --------------------------------------------------

def display_results(results):

    if not results:
        print("No relevant documents found.")
        return

    print("\n========== RETRIEVAL RESULTS ==========")

    for rank, result in enumerate(results, start=1):

        print(f"\nResult {rank}")
        print("-" * 50)

        print("Document ID:", result["id"])

        print(
            "Similarity Score:",
            round(result["similarity_score"], 4)
        )

        print("Document:")
        print(result["text"])

        print("Metadata:")
        print(result["metadata"])

    print("\n========== RETRIEVAL COMPLETED ==========")


# --------------------------------------------------
# 5. TEST RETRIEVAL
# --------------------------------------------------

def main():

    print("\n========== DATAINSIGHT AI ==========")
    print("E5 document retrieval started.")

    question = (
        "Which monitoring station recorded "
        "the highest average PM2.5?"
    )

    print("\nUser question:")
    print(question)

    results = retrieve_documents(
        query=question,
        top_k=3
    )

    display_results(results)


if __name__ == "__main__":
    main()
