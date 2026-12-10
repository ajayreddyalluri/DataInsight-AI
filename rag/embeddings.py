
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DOCUMENT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "rag_documents.jsonl"
)

# Separate directory to preserve the existing MiniLM embeddings.
OUTPUT_DIR = (
    PROJECT_ROOT / "data" / "processed" / "embeddings_e5"
)

EMBEDDINGS_PATH = OUTPUT_DIR / "embeddings.npy"
METADATA_PATH = OUTPUT_DIR / "embedding_metadata.json"

MODEL_NAME = "intfloat/e5-small-v2"
EXPECTED_DIMENSION = 384

DOCUMENT_PREFIX = "passage: "


# ==========================================
# 2. LOAD DOCUMENTS
# ==========================================

def load_documents():

    if not DOCUMENT_PATH.exists():
        raise FileNotFoundError(
            f"Document file not found: {DOCUMENT_PATH}"
        )

    documents = []

    with open(DOCUMENT_PATH, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                document = json.loads(line)

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON at line {line_number}"
                ) from error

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
                    f"Empty document text at line {line_number}"
                )

            documents.append(document)

    if not documents:
        raise ValueError("No documents were loaded.")

    ids = [document["id"] for document in documents]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate document IDs detected.")

    print(f"Documents loaded: {len(documents)}")

    return documents


# ==========================================
# 3. LOAD E5 MODEL
# ==========================================

def load_model():

    print("\nLoading E5 embedding model...")
    print("Model:", MODEL_NAME)

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    dimension = model.get_sentence_embedding_dimension()

    if dimension != EXPECTED_DIMENSION:
        raise ValueError(
            f"Expected {EXPECTED_DIMENSION} dimensions, "
            f"but received {dimension}."
        )

    print("Embedding dimensions:", dimension)

    return model


# ==========================================
# 4. GENERATE DOCUMENT EMBEDDINGS
# ==========================================

def generate_embeddings(documents, model):

    texts = [
        DOCUMENT_PREFIX + document["text"]
        for document in documents
    ]

    print("\nGenerating E5 document embeddings...")

    embeddings = model.encode(
        texts,
        batch_size=8,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    embeddings = np.asarray(
        embeddings,
        dtype=np.float32
    )

    expected_shape = (
        len(documents),
        EXPECTED_DIMENSION
    )

    if embeddings.shape != expected_shape:
        raise ValueError(
            f"Unexpected embedding shape: {embeddings.shape}"
        )

    if not np.isfinite(embeddings).all():
        raise ValueError(
            "Embeddings contain NaN or infinite values."
        )

    print("Embedding generation successful.")
    print("Embedding shape:", embeddings.shape)

    return embeddings


# ==========================================
# 5. SAVE EMBEDDINGS AND METADATA
# ==========================================

def save_embeddings(documents, embeddings):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    np.save(
        EMBEDDINGS_PATH,
        embeddings
    )

    metadata = {
        "model": MODEL_NAME,
        "dimensions": EXPECTED_DIMENSION,
        "document_count": len(documents),
        "normalized": True,
        "document_prefix": DOCUMENT_PREFIX,
        "query_prefix": "query: ",
        "documents": [
            {
                "id": document["id"],
                "metadata": document.get("metadata", {})
            }
            for document in documents
        ]
    }

    with open(
        METADATA_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nE5 embedding files saved:")
    print("Embeddings:", EMBEDDINGS_PATH)
    print("Metadata:", METADATA_PATH)


# ==========================================
# 6. VERIFY SAVED EMBEDDINGS
# ==========================================

def verify_embeddings():

    saved = np.load(EMBEDDINGS_PATH)

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    assert saved.shape[0] == metadata["document_count"]
    assert saved.shape[1] == EXPECTED_DIMENSION
    assert metadata["model"] == MODEL_NAME
    assert metadata["normalized"] is True
    assert np.isfinite(saved).all()

    norms = np.linalg.norm(saved, axis=1)

    assert np.allclose(norms, 1.0, atol=1e-4)

    print("\n========== E5 EMBEDDING VALIDATION ==========")
    print("PASS: E5 embeddings saved")
    print("PASS: Correct number of vectors")
    print("PASS: Correct embedding dimensions")
    print("PASS: All vectors are normalized")
    print("PASS: No invalid numerical values")

    print("Verified shape:", saved.shape)


# ==========================================
# 7. MAIN EXECUTION
# ==========================================

def main():

    print("\n========== DATAINSIGHT AI ==========")
    print("E5 embedding generation started.")

    documents = load_documents()

    model = load_model()

    embeddings = generate_embeddings(
        documents,
        model
    )

    save_embeddings(
        documents,
        embeddings
    )

    verify_embeddings()

    print("\n========== E5 EMBEDDINGS COMPLETED ==========")


if __name__ == "__main__":
    main()
