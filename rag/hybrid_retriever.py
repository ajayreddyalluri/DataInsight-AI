
from datetime import date, datetime
import json

import pandas as pd

from rag.retriever import retrieve_documents
from rag.sql_retriever import (
    get_station_averages,
    get_highest_daily_average,
    get_daily_trend,
)


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

DEFAULT_TOP_K = 3


# --------------------------------------------------
# 2. CONVERT SQL RESULTS INTO JSON-SAFE RECORDS
# --------------------------------------------------

def dataframe_to_records(dataframe):
    """
    Convert a Pandas DataFrame into a list of
    dictionaries that can safely be used as evidence.
    """

    records = dataframe.to_dict(orient="records")

    cleaned_records = []

    for record in records:
        cleaned_record = {}

        for key, value in record.items():

            # Convert missing values to None.
            if pd.isna(value):
                value = None

            # Convert dates and timestamps to strings.
            elif isinstance(value, (date, datetime)):
                value = value.isoformat()

            # Convert NumPy values to normal Python values.
            elif hasattr(value, "item"):
                value = value.item()

            cleaned_record[key] = value

        cleaned_records.append(cleaned_record)

    return cleaned_records


# --------------------------------------------------
# 3. IDENTIFY WHICH SQL QUERY IS RELEVANT
# --------------------------------------------------

def retrieve_sql_evidence(query):
    """
    Select the appropriate DuckDB query
    based on the user's question.
    """

    question = query.lower()

    # Questions about daily peaks.
    daily_peak_terms = [
        "highest daily",
        "maximum daily",
        "peak daily",
        "worst day",
        "highest pm2.5 on",
    ]

    # Questions about changes over time.
    trend_terms = [
        "trend",
        "over time",
        "day by day",
        "each day",
        "daily changes",
    ]

    # Questions comparing stations or their averages.
    station_terms = [
        "station",
        "monitoring location",
        "highest average",
        "average by location",
        "compare",
        "which location",
    ]

    if any(term in question for term in daily_peak_terms):

        dataframe = get_highest_daily_average()

        return {
            "query_type": "highest_daily_average",
            "description": (
                "Station and date with the highest recorded "
                "daily average PM2.5."
            ),
            "records": dataframe_to_records(dataframe),
        }

    elif any(term in question for term in trend_terms):

        dataframe = get_daily_trend()

        return {
            "query_type": "daily_trend",
            "description": (
                "Measurement-weighted PM2.5 averages "
                "grouped by date."
            ),
            "records": dataframe_to_records(dataframe),
        }

    elif any(term in question for term in station_terms):

        dataframe = get_station_averages()

        return {
            "query_type": "station_averages",
            "description": (
                "Measurement-weighted PM2.5 averages "
                "for each monitoring station."
            ),
            "records": dataframe_to_records(dataframe),
        }

    # No matching numerical query was identified.
    return {
        "query_type": "not_required",
        "description": (
            "No matching SQL query was selected "
            "for this question."
        ),
        "records": [],
    }


# --------------------------------------------------
# 4. RETRIEVE SEMANTIC EVIDENCE USING FAISS
# --------------------------------------------------

def retrieve_vector_evidence(query, top_k=DEFAULT_TOP_K):
    """
    Retrieve relevant text documents using FAISS.
    """

    documents = retrieve_documents(
        query=query,
        top_k=top_k,
    )

    evidence = []

    for document in documents:

        evidence.append({
            "document_id": document["id"],
            "text": document["text"],
            "similarity_score": float(
                document["similarity_score"]
            ),
            "metadata": document["metadata"],
        })

    return evidence


# --------------------------------------------------
# 5. COMBINE SQL AND VECTOR EVIDENCE
# --------------------------------------------------

def hybrid_retrieve(query, top_k=DEFAULT_TOP_K):
    """
    Combine structured SQL evidence and
    semantic vector evidence.
    """

    if not isinstance(query, str):
        raise TypeError("Query must be a string.")

    query = query.strip()

    if not query:
        raise ValueError("Query cannot be empty.")

    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
        raise ValueError("top_k must be a positive integer.")

    print("\n========== HYBRID RETRIEVAL ==========")

    print("\nUser question:")
    print(query)

    # Retrieve exact numerical information.
    sql_evidence = retrieve_sql_evidence(query)

    # Retrieve semantically relevant documents.
    vector_evidence = retrieve_vector_evidence(
        query=query,
        top_k=top_k,
    )

    result = {
        "query": query,
        "sql_evidence": sql_evidence,
        "vector_evidence": vector_evidence,
    }

    print("\nSQL evidence type:")
    print(sql_evidence["query_type"])

    print("\nSQL records retrieved:")
    print(len(sql_evidence["records"]))

    print("\nVector documents retrieved:")
    print(len(vector_evidence))

    print("\n========== HYBRID RETRIEVAL COMPLETED ==========")

    return result


# --------------------------------------------------
# 6. TEST THE HYBRID RETRIEVER
# --------------------------------------------------

def main():

    question = (
        "Which monitoring station recorded "
        "the highest average PM2.5?"
    )

    result = hybrid_retrieve(
        query=question,
        top_k=3,
    )

    print("\n========== RETRIEVED EVIDENCE ==========")

    print(
        json.dumps(
            result,
            indent=4,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
