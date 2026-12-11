
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import router
from api.schemas import HealthResponse


app = FastAPI(
    title="DataInsight AI",
    description="AI-powered air quality data analytics and RAG API",
    version="1.0.0"
)

# Allow the React development server to communicate with FastAPI.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "https://data-insight-ai-xi.vercel.app",
],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="healthy",
        service="DataInsight AI"
    )


@app.get("/")
def root():
    return {
        "message": "Welcome to DataInsight AI",
        "docs": "/docs",
        "health": "/health"
    }
