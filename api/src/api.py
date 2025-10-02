from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from config import model, CORS_ALLOW_ORIGINS, CORS_ALLOW_CREDENTIALS, CORS_ALLOW_METHODS, CORS_ALLOW_HEADERS
from database import initialize_pool, close_pool, get_db_connection, get_db_cursor

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGINS,
    allow_credentials=CORS_ALLOW_CREDENTIALS,
    allow_methods=CORS_ALLOW_METHODS,
    allow_headers=CORS_ALLOW_HEADERS,
)

class SearchRequest(BaseModel):
    q: str
    limit: int = 10

@app.on_event("startup")
async def startup_event():
    initialize_pool()

@app.on_event("shutdown")
async def shutdown_event():
    close_pool()

@app.post("/v1/search")
async def search(request: SearchRequest):
    query_embedding = model.encode([request.q])[0]
    
    with get_db_connection() as conn:
        with get_db_cursor(conn) as cursor:
            embedding = query_embedding.tolist()
            cursor.execute("""
                SELECT id, url, content, embedding <-> %s::vector AS distance
                FROM articles
                ORDER BY embedding <-> %s::vector
                LIMIT %s
            """, (embedding, embedding, request.limit))
            
            results = cursor.fetchall()
            return {"query": request.q, "results": results}