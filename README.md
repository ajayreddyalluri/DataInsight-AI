# DataInsight AI
### An End-to-End Data Engineering and AI-Powered Analytics Platform

## 1. Project Overview

DataInsight AI is an end-to-end data engineering and analytics platform built using public air-quality data from OpenAQ.

The platform processes PM2.5 observations through a Bronze, Silver and Gold data pipeline using PySpark and Delta Lake. It provides analytical queries through DuckDB and natural-language question answering through a hybrid Retrieval-Augmented Generation (RAG) system.

The RAG system combines SQL-based analytics, E5 embeddings, FAISS vector search and an optional locally hosted Qwen model through Ollama.

A React dashboard provides visual access to air-quality analytics and the AI assistant.

## 2. Project Objectives

- Ingest public air-quality observations.
- Process data using PySpark.
- Implement Bronze, Silver and Gold data layers.
- Store processed data using Delta Lake and Parquet.
- Validate data quality using Great Expectations.
- Generate analytical datasets and KPIs.
- Query Gold datasets using DuckDB.
- Generate semantic embeddings using E5.
- Build a FAISS vector index.
- Implement hybrid SQL and vector retrieval.
- Expose question answering through FastAPI.
- Build an interactive React analytics dashboard.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.11 |
| Data source | OpenAQ API |
| Data processing | Apache Spark / PySpark |
| Data storage | Delta Lake / Parquet |
| Data quality | Great Expectations |
| SQL analytics | DuckDB |
| Embedding model | intfloat/e5-small-v2 |
| Vector database/index | FAISS |
| LLM | Qwen 2.5 3B through Ollama |
| Backend API | FastAPI |
| Frontend | React, Vite |
| Charts | Recharts |
| Optional dashboard | Streamlit, Plotly |
| Testing | Pytest |

## 4. System Architecture

```mermaid
flowchart TD
    A[OpenAQ API] --> B[Data Ingestion]
    B --> C[Bronze Layer]
    C --> D[Silver Transformation]
    D --> E[Great Expectations]
    E --> F[Gold Dataset]
    F --> G[DuckDB Analytics]
    F --> H[RAG Document Generation]
    H --> I[E5 Embeddings]
    I --> J[FAISS Vector Index]
    G --> K[Hybrid Retrieval]
    J --> K
    K --> L[Answer Generation]
    L --> M[FastAPI]
    M --> N[React Frontend]
    M --> O[Structured Answers and Sources]
```

## 5. Dataset Scope and Results

**Data source:** OpenAQ public air-quality API
**Measurement:** PM2.5
**Geographic scope:** Selected monitoring stations in Delhi, India.

Current pipeline results:

| Metric | Result |
|---|---:|
| Silver measurements | 412 |
| Monitoring stations | 3 |
| Gold daily records | 24 |
| Gold coverage | 8 days |
| RAG documents | 24 |
| Embedding dimensions | 384 |
| FAISS vectors | 24 |
| Great Expectations checks | 8 passed |

The dataset represents selected monitoring stations and should not be interpreted as a complete representation of Delhi or India.

## 6. Project Structure

```text
Data Engineer/
│
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── routes.py
│   └── schemas.py
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── processed/
│       ├── gold_air_quality_clean/
│       ├── embeddings_e5/
│       ├── faiss_e5/
│       └── rag_documents.jsonl
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── package-lock.json
│
├── rag/
│   ├── build_documents.py
│   ├── embeddings.py
│   ├── generator.py
│   ├── hybrid_retriever.py
│   ├── retriever.py
│   ├── sql_retriever.py
│   └── vector_store.py
│
├── scripts/
│   └── manual_checks/
│
├── src/
│   ├── ingestion/
│   ├── transformation/
│   ├── analytics/
│   └── validation/
│
├── tests/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Generated raw data, local Delta data, virtual environments, screenshots and temporary Spark files are excluded from version control.

## 7. Environment Setup

### Prerequisites

- Python 3.11
- Node.js and npm
- Java compatible with your installed Spark version
- Git
- Ollama (for local LLM generation)

### Clone the repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
cd "Data Engineer"
```

### Create a virtual environment

```powershell
python -m venv .venv
```

On Windows PowerShell, if script activation is restricted, use the environment's Python executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Configure environment variables

Create a local `.env` file using `.env.example` as a reference.

Do not commit API keys or secrets.

### Configure Ollama

Install Ollama separately and download the model:

```powershell
ollama pull qwen2.5:3b
```

Start Ollama before making requests that require local LLM generation.

SQL-backed analytical queries can be answered directly from retrieved data.

## 8. Data Pipeline Execution

Run commands from the project root.

### Ingestion

```powershell
python src/ingestion/fetch_openaq.py
python src/ingestion/inspect_openaq.py
python src/ingestion/fetch_pm25_measurements.py
```

### Transformations

```powershell
python src/transformation/bronze.py
python src/transformation/silver.py
python src/transformation/gold.py
```

### Data validation

```powershell
python src/validation/validate_silver.py
```

### Analytics

```powershell
python src/analytics/query_gold.py
```

Note: Spark on Windows may require Hadoop `winutils.exe` and appropriate `HADOOP_HOME` and Spark temporary-directory configuration. Configure these for your local environment before running the pipeline.

## 9. RAG Pipeline

Build RAG documents:

```powershell
python rag/build_documents.py
```

Generate embeddings:

```powershell
python rag/embeddings.py
```

Build the FAISS index:

```powershell
python rag/vector_store.py
```

The embedding pipeline uses `intfloat/e5-small-v2` and produces 384-dimensional embeddings. The vector index supports semantic retrieval over the generated air-quality documents.

## 10. Run the FastAPI Backend

From the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --reload
```

API endpoints:

| Endpoint | Purpose |
|---|---|
| `/health` | Service health |
| `/ask` | Natural-language question answering |
| `/analytics/summary` | Analytics summary |
| `/analytics/stations` | Station-level statistics |
| `/analytics/trend` | Daily PM2.5 trend |
| `/analytics/highest-daily` | Highest daily average |

API documentation:

- http://127.0.0.1:8000/docs
- http://127.0.0.1:8000/health

### Example `/ask` request

```json
{
  "q": "Which monitoring station recorded the highest average PM2.5?"
}
```

The response contains:

```json
{
  "answer": "Answer generated from retrieved evidence",
  "sources": [],
  "confidence": 0.80
}
```

The confidence score is a heuristic based on retrieval evidence, not a statistically calibrated probability.

## 11. Run the React Frontend

Open a second PowerShell terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open the Vite development URL displayed in the terminal, normally:

http://localhost:5173

Make sure the FastAPI backend is running at the same time.

## 12. Optional Streamlit Dashboard

From the project root:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

The dashboard provides an alternative interface for exploring the analytics.

### Project Screenshots and API Evidence

#### React Dashboard
![DataInsight AI Dashboard](docs/images/Dashboard.png)

#### FastAPI Swagger UI
![FastAPI Swagger UI](docs/images/Swagger%20UI.png)

#### RAG Query 1 — Highest Average PM2.5 Station
![Highest Average PM2.5 Query](docs/images/Ask_Query_1.png)

#### RAG Query 2 — Highest Daily Average PM2.5
![Highest Daily Average PM2.5 Query](docs/images/Ask_Query_2.png)


## 13. Example Questions

1. Which monitoring station recorded the highest average PM2.5?
2. Which station recorded the highest daily average PM2.5?
3. Summarize the PM2.5 observations for Anand Vihar on 2026-12-06.
4. Show the daily PM2.5 trend across all monitoring stations.

## 14. Testing and Validation

Run the automated test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Run individual test modules:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_sql_retriever.py -v
.\.venv\Scripts\python.exe -m pytest tests/test_vector_retriever.py -v
.\.venv\Scripts\python.exe -m pytest tests/test_generator.py -v
.\.venv\Scripts\python.exe -m pytest tests/test_api.py -v
```

Verified during development:

- 16 automated tests passed.
- 8 Great Expectations checks passed.
- FastAPI health endpoint returned a healthy status.
- SQL-backed question answering returned source records.
- React frontend build completed successfully.

## 15. Limitations

- The dataset covers only selected Delhi monitoring stations.
- Historical coverage is limited to the currently ingested date range.
- SQL analytics and semantic retrieval handle different types of questions.
- Confidence values are heuristic.
- Local LLM generation requires Ollama and a downloaded model.
- The current implementation is designed for local execution.

## 16. Future Improvements

- Expand monitoring station coverage.
- Implement incremental data ingestion.
- Add Docker-based deployment.
- Introduce automated pipeline scheduling.
- Add monitoring and logging.
- Explore Kafka for streaming ingestion.

## 17. Author


# DataInsight AI

AI-Powered Air Quality Analytics Platform

**Live Demo:** https://data-insight-ai-xi.vercel.app/

**GitHub Repository:** https://github.com/ajayrreddyalluri/DataInsight-AI

Explore air-quality data, analyze pollution trends, compare monitoring stations, and ask natural-language questions using an AI-powered analytics assistant.

