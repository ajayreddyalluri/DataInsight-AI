
import json
import requests

from rag.hybrid_retriever import hybrid_retrieve


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"
REQUEST_TIMEOUT = 120


# --------------------------------------------------
# 2. PREPARE EVIDENCE
# --------------------------------------------------

def prepare_evidence(retrieval_result):

    sql_evidence = retrieval_result.get("sql_evidence", {})
    vector_evidence = retrieval_result.get("vector_evidence", [])

    context = {
        "sql_evidence": sql_evidence,
        "vector_evidence": vector_evidence,
    }

    sources = []

    if sql_evidence.get("records"):
        sources.append({
            "type": "DuckDB SQL",
            "query_type": sql_evidence.get("query_type"),
            "records": sql_evidence["records"],
        })

    for document in vector_evidence:
        sources.append({
            "type": "FAISS vector search",
            "document_id": document["document_id"],
            "similarity_score": document["similarity_score"],
            "text": document["text"],
        })

    return context, sources


# --------------------------------------------------
# 3. GENERATE EXACT ANSWERS FROM SQL
# --------------------------------------------------

def generate_sql_answer(sql_evidence):
    """
    Answer supported numerical questions directly
    from DuckDB results instead of asking the LLM
    to calculate or compare numerical values.
    """

    query_type = sql_evidence.get("query_type")
    records = sql_evidence.get("records", [])

    if not records:
        return None

    # Highest measurement-weighted station average.
    if query_type == "station_averages":

        highest = max(
            records,
            key=lambda row: row["weighted_avg_pm25"]
        )

        name = highest["location_name"]
        average = highest["weighted_avg_pm25"]
        count = int(highest["total_measurements"])

        return (
            f"{name} recorded the highest measurement-weighted "
            f"average PM2.5 at {average:.2f}, based on "
            f"{count} measurements."
        )

    # Highest daily average.
    if query_type == "highest_daily_average":

        highest = max(
            records,
            key=lambda row: row["avg_pm25"]
       )

        name = highest["location_name"]
        measurement_date = str(
            highest["measurement_date"]
        ).split("T")[0]

        average = highest["avg_pm25"]
        maximum = highest["max_pm25"]

        return (
            f"{name} recorded the highest daily average "
            f"PM2.5 of {average:.2f} on {measurement_date}. "
            f"The maximum individual recorded value for "
            f"that station and date was {maximum:.2f}."
        )

    # Daily trend.
    if query_type == "daily_trend":

        lines = []

        for record in records:
            measurement_date = str(
                record["measurement_date"]
            ).split("T")[0]

            average = record["avg_pm25"]

            lines.append(
                f"{measurement_date}: {average:.2f}"
            )

        return (
            "The measurement-weighted daily PM2.5 averages "
            "were:\n" + "\n".join(lines)
        )

    return None


# --------------------------------------------------
# 4. CREATE PROMPT FOR QWEN
# --------------------------------------------------

def create_prompt(question, context):

    evidence_text = json.dumps(
        context,
        indent=2,
        ensure_ascii=False,
        default=str,
    )

    return f"""
You are DataInsight AI, a data analysis assistant.

Answer the user's question using only the evidence below.

Rules:
1. Never invent facts or numerical values.
2. Use retrieved documents for relevant explanations.
3. Do not treat vector similarity scores as measurements.
4. If evidence is insufficient, say so.
5. Keep the answer clear and concise.

Retrieved evidence:

{evidence_text}

User question:

{question}

Answer:
"""


# --------------------------------------------------
# 5. CALL LOCAL QWEN MODEL
# --------------------------------------------------

def call_ollama(prompt):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
        },
        timeout=REQUEST_TIMEOUT,
    )

    response.raise_for_status()

    result = response.json()

    answer = result.get("response", "").strip()

    if not answer:
        raise ValueError("Ollama returned an empty answer.")

    return answer


# --------------------------------------------------
# 6. HEURISTIC CONFIDENCE
# --------------------------------------------------

def calculate_confidence(context):

    sql_records = context["sql_evidence"].get("records", [])
    vector_documents = context.get("vector_evidence", [])

    if sql_records and vector_documents:
        return 0.85

    if sql_records:
        return 0.80

    if vector_documents:
        return 0.60

    return 0.0


# --------------------------------------------------
# 7. MAIN ANSWER GENERATION
# --------------------------------------------------

def generate_answer(question, retrieval_result=None):

    if not isinstance(question, str):
        raise TypeError("Question must be a string.")

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if retrieval_result is None:
        retrieval_result = hybrid_retrieve(
            query=question,
            top_k=3,
        )

    context, sources = prepare_evidence(retrieval_result)

    sql_evidence = context["sql_evidence"]
    vector_evidence = context["vector_evidence"]

    if not sql_evidence.get("records") and not vector_evidence:
        return {
            "answer": (
                "I could not find sufficient relevant "
                "information in the available dataset."
            ),
            "sources": [],
            "confidence": 0.0,
        }

    # First: Try to answer from exact SQL evidence.
    sql_answer = generate_sql_answer(sql_evidence)

    if sql_answer is not None:

        print("\nAnswer generated using authoritative SQL results.")

        # Exact numerical answers are supported by DuckDB SQL.
        sql_sources = [
            source for source in sources
            if source["type"] == "DuckDB SQL"
        ]

        return {
            "answer": sql_answer,
            "sources": sql_sources,
            "confidence": 0.80,
        }

    # Otherwise: Use Qwen for semantic questions.
    print("\nAnswer generated using Qwen through Ollama.")

    prompt = create_prompt(
        question=question,
        context=context,
    )

    answer = call_ollama(prompt)

    return {
        "answer": answer,
        "sources": sources,
        "confidence": calculate_confidence(context),
    }


# --------------------------------------------------
# 8. TEST
# --------------------------------------------------


def main():

    test_questions = [
        "Which monitoring station recorded the highest average PM2.5?",

        "Which station and date recorded the highest daily average PM2.5?",

        "Summarize the PM2.5 observations for Anand Vihar on 2026-12-06.",
    ]

    print("\n========== DATAINSIGHT AI ==========")

    for number, question in enumerate(test_questions, start=1):

        print(f"\n========== TEST {number} ==========")
        print("Question:", question)

        try:
            result = generate_answer(question)

            print("\nAnswer:")
            print(result["answer"])

            print("\nConfidence (heuristic):")
            print(result["confidence"])

            print("\nSource types:")

            for source in result["sources"]:
                print("-", source["type"])

        except requests.exceptions.RequestException as error:
            print("\nOllama connection error:")
            print(error)

        except Exception as error:
            print("\nError:")
            print(error)


if __name__ == "__main__":
    main()
