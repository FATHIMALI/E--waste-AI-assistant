from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from models import EwasteQuery, EwasteResponse
from .rag_engine import RAGEngine
from typing import Dict, List

# Create FastAPI app
app = FastAPI(
    title="E-Waste Regulatory Assistant",
    description="AI-powered assistant for e-waste management",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG engine
print("🚀 Starting E-Waste Assistant API...")
rag_engine = RAGEngine()
print("✅ API ready!")

@app.get("/")
async def root():
    return {
        "message": "E-Waste Regulatory Assistant API",
        "status": "running",
        "version": "1.0.0",
        "dataset_size": len(rag_engine.df) if rag_engine.df is not None else 0
    }

@app.post("/analyze", response_model=EwasteResponse)
async def analyze_ewaste(query: EwasteQuery):
    """Analyze e-waste query and provide recommendations"""
    try:
        result = rag_engine.process_query(query.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")

@app.get("/stats")
async def get_stats():
    """Get dataset statistics"""
    try:
        stats = rag_engine.get_analytics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search")
async def search_devices(
    q: str = Query(..., description="Search query"),
    limit: int = Query(10, description="Number of results")
):
    """Search devices in dataset"""
    try:
        devices = rag_engine.data_loader.search_devices(q)
        results = devices.head(limit).to_dict('records')
        return {
            "query": q,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "dataset_loaded": rag_engine.df is not None,
        "vector_store_ready": rag_engine.vector_store.index is not None
    }