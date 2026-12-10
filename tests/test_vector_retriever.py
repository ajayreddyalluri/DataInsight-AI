
import numpy as np
import pytest

from rag.retriever import (
    generate_query_embedding,
    retrieve_documents,
)


def test_query_embedding_shape_and_type():
    embedding = generate_query_embedding(
        "Which station recorded the highest PM2.5?"
    )

    assert isinstance(embedding, np.ndarray)
    assert embedding.shape == (384,)
    assert embedding.dtype == np.float32


def test_query_embedding_is_normalized():
    embedding = generate_query_embedding(
        "Summarize Anand Vihar air quality."
    )

    assert np.linalg.norm(embedding) == pytest.approx(
        1.0, abs=1e-5
    )


def test_empty_query_is_rejected():
    with pytest.raises(ValueError):
        generate_query_embedding("   ")


def test_invalid_top_k_is_rejected():
    with pytest.raises(ValueError):
        retrieve_documents(
            "Find Anand Vihar observations.",
            top_k=0
        )


def test_anand_vihar_date_retrieval():
    results = retrieve_documents(
        "Summarize the PM2.5 observations for Anand Vihar on 2026-12-06.",
        top_k=3
    )

    assert len(results) > 0

    # The matching date-specific document should rank first.
    assert results[0]["id"] == "station_235_2026-12-06"

    for result in results:
        assert "id" in result
        assert "text" in result
        assert "similarity_score" in result
        assert isinstance(result["text"], str)
        assert np.isfinite(result["similarity_score"])
