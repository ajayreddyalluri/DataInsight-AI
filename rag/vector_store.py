
import json
from pathlib import Path

import faiss
import numpy as np


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

EMBEDDINGS_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "embeddings_e5"
    / "embeddings.npy"
)

EMBEDDING_METADATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "embeddings_e5"
    / "embedding_metadata.json"
)

DOCUMENTS_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "rag_documents.jsonl"
)

INDEX_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "faiss_e5"
)

INDEX_FILE = INDEX_DIR / "pm25.index"
METADATA_FILE = INDEX_DIR / "vector_metadata.json"

MODEL_NAME = "intfloat/e5-small-v2"


# ==========================================
# 2. LOAD DOCUMENTS
# ==========================================

def load_documents():

    if not DOCUMENTS_FILE.exists():
        raise FileNotFoundError(
            f"Documents file not found: {DOCUMENTS_FILE}"
        )

    documents = []

    with open(
        DOCUMENTS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            document = json.loads(line)

            if not document.get("id"):
                raise ValueError(
                    f"Missing document ID at line {line_number}"
                )

            if not isinstance(document.get("text"), str):
                raise ValueError(
                    f"Invalid document text at line {line_number}"
                )

            if not document["text"].strip():
                raise ValueError(
                    f"Empty document at line {line_number}"
                )

            documents.append(document)

    if not documents:
        raise ValueError("No documents were loaded.")

    ids = [doc["id"] for doc in documents]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate document IDs found.")

    print(f"Documents loaded: {len(documents)}")

    return documents


# ==========================================
# 3. LOAD E5 EMBEDDINGS
# ==========================================

def load_embeddings():

    if not EMBEDDINGS_FILE.exists():
        raise FileNotFoundError(
            f"E5 embeddings not found: {EMBEDDINGS_FILE}"
        )

    if not EMBEDDING_METADATA_FILE.exists():
        raise FileNotFoundError(
            f"E5 embedding metadata not found: "
            f"{EMBEDDING_METADATA_FILE}"
        )

    embeddings = np.load(EMBEDDINGS_FILE)

    embeddings = np.asarray(
        embeddings,
        dtype=np.float32
    )

    with open(
        EMBEDDING_METADATA_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        embedding_metadata = json.load(file)

    if embedding_metadata.get("model") != MODEL_NAME:
        raise ValueError("Embedding model mismatch.")

    if embeddings.ndim != 2:
        raise ValueError("Embeddings must be two-dimensional.")

    if embeddings.shape[1] != 384:
        raise ValueError("Unexpected embedding dimension.")

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain invalid values.")

    if not np.allclose(
        np.linalg.norm(embeddings, axis=1),
        1.0,
        atol=1e-4
    ):
        raise ValueError("Embeddings are not normalized.")

    print("E5 embeddings loaded:", embeddings.shape)

    return embeddings, embedding_metadata


# ==========================================
# 4. CREATE FAISS INDEX
# ==========================================

def create_faiss_index(embeddings):

    dimension = embeddings.shape[1]

    # Copy vectors before normalization.
    vectors = embeddings.copy()

    # Inner product over normalized vectors
    # is equivalent to cosine similarity.
    faiss.normalize_L2(vectors)

    index = faiss.IndexFlatIP(dimension)

    index.add(vectors)

    print("\nFAISS E5 index created.")
    print("Vector count:", index.ntotal)
    print("Vector dimensions:", index.d)

    return index


# ==========================================
# 5. SAVE INDEX AND METADATA
# ==========================================

def save_index(index, documents):

    INDEX_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    faiss.write_index(
        index,
        str(INDEX_FILE)
    )

    metadata = {
        "model": MODEL_NAME,
        "index_type": "IndexFlatIP",
        "similarity_metric": "cosine_similarity",
        "document_count": len(documents),
        "embedding_dimension": index.d,
        "normalized": True,
        "query_prefix": "query: ",
        "documents": documents
    }

    with open(
        METADATA_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nE5 FAISS files saved:")
    print("Index:", INDEX_FILE)
    print("Metadata:", METADATA_FILE)


# ==========================================
# 6. LOAD SAVED INDEX
# ==========================================

def load_saved_index():

    if not INDEX_FILE.exists():
        raise FileNotFoundError(
            f"E5 FAISS index not found: {INDEX_FILE}"
        )

    if not METADATA_FILE.exists():
        raise FileNotFoundError(
            f"E5 FAISS metadata not found: {METADATA_FILE}"
        )

    index = faiss.read_index(str(INDEX_FILE))

    with open(
        METADATA_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    if metadata.get("model") != MODEL_NAME:
        raise ValueError("FAISS embedding model mismatch.")

    if index.ntotal != metadata["document_count"]:
        raise ValueError("Index vector count mismatch.")

    if index.d != metadata["embedding_dimension"]:
        raise ValueError("Index dimension mismatch.")

    return index, metadata


# ==========================================
# 7. SEARCH DOCUMENTS
# ==========================================

def search_documents(query_embedding, top_k=3):

    index, metadata = load_saved_index()

    query_vector = np.asarray(
        query_embedding,
        dtype=np.float32
    )

    if query_vector.ndim == 1:
        query_vector = query_vector.reshape(1, -1)

    if query_vector.shape != (1, index.d):
        raise ValueError(
            f"Expected query shape (1, {index.d}), "
            f"received {query_vector.shape}"
        )

    if not np.isfinite(query_vector).all():
        raise ValueError("Invalid query embedding.")

    if np.linalg.norm(query_vector) == 0:
        raise ValueError("Query embedding cannot be zero.")

    faiss.normalize_L2(query_vector)

    top_k = max(1, min(top_k, index.ntotal))

    scores, indices = index.search(
        query_vector,
        top_k
    )

    results = []

    for score, document_index in zip(
        scores[0],
        indices[0]
    ):

        if document_index < 0:
            continue

        document = metadata["documents"][int(document_index)]

        results.append({
            "id": document["id"],
            "text": document["text"],
            "metadata": document.get("metadata", {}),
            "similarity_score": float(score)
        })

    return results


# ==========================================
# 8. MAIN EXECUTION
# ==========================================

def main():

    print("\n========== DATAINSIGHT AI ==========")
    print("E5 FAISS index creation started.")

    documents = load_documents()

    embeddings, embedding_metadata = load_embeddings()

    if len(documents) != len(embeddings):
        raise ValueError(
            "Document count does not match embedding count."
        )

    embedding_ids = [
        item["id"]
        for item in embedding_metadata["documents"]
    ]

    document_ids = [
        item["id"]
        for item in documents
    ]

    if embedding_ids != document_ids:
        raise ValueError(
            "Document order does not match embedding metadata."
        )

    index = create_faiss_index(embeddings)

    save_index(index, documents)

    loaded_index, loaded_metadata = load_saved_index()

    print("\n========== E5 VECTOR STORE VALIDATION ==========")

    assert loaded_index.ntotal == len(documents)
    print("PASS: Correct number of indexed vectors")

    assert loaded_index.d == 384
    print("PASS: Correct embedding dimensions")

    assert loaded_metadata["model"] == MODEL_NAME
    print("PASS: Correct embedding model")

    print("PASS: Index saved and reloaded")

    print("\n========== E5 VECTOR STORE COMPLETED ==========")


if __name__ == "__main__":
    main()
