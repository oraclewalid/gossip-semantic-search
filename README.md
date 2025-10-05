# Semantic Layer Assessment

This project implements a semantic search system using vector embeddings, for creating a semantic layer over web content.

## System Architecture

The architecture consisting of data ingestion, processing, and retrieval layers:

```
┌─────────────────────────────────────────────────────────────────┐
│                     DATA INGESTION LAYER                        │
│  ┌──────────────┐         ┌──────────────┐                      │
│  │   Sitemap    │────────▶│   Scraper    │────────▶ Raw HTML    │
│  │   Parser     │         │    Module    │         Files        │
│  └──────────────┘         └──────────────┘                      │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PROCESSING LAYER                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │  HTML Clean  │───▶│  Embedding   │───▶│  PostgreSQL  │       │
│  │   & Extract  │    │  Generation  │    │  + pgvector  │       │
│  └──────────────┘    └──────────────┘    └──────────────┘       │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                      RETRIEVAL LAYER                            │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   Query      │───▶│   FastAPI    │───▶│   Vector     │       │
│  │  Embedding   │    │   Endpoint   │    │   Search     │       │
│  └──────────────┘    └──────────────┘    └──────────────┘       │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
                            ┌──────────────┐
                            │   Web UI     │
                            │ (search.html)│
                            └──────────────┘
```

### Architecture Components

#### 1. Scraper
- **Input:** Website sitemap URL
- **Processing:**
  - Parses sitemap.xml
  - Downloads HTML content
  - Stores raw files
- **Output:** Local directory of HTML files
- **Tech Stack:** Python, pandas

#### 2. Processing Layer
- **Input:** Raw HTML files from dataset directory
- **Processing:**
  - Cleans HTML (removes scripts, styles, tags)
  - Generates 384-dimensional embeddings using all-MiniLM-L6-v2
  - Stores content and vectors in PostgreSQL with pgvector extension
- **Output:** Structured data in `articles` table (id, url, content, embedding)
- **Tech Stack:** Python, SentenceTransformers, PostgreSQL

#### 3. API
- **Input:** Search query via REST API
- **Processing:**
  - Converts query to embedding using same model
  - Performs vector similarity search (cosine distance)
  - Returns top-k most similar documents
- **Output:** JSON response with ranked results
- **Tech Stack:** FastAPI

#### 4. Web UI
- **Input:** User search queries
- **Processing:** Async API calls to backend, URL formatting
- **Tech Stack:**  JavaScript

## Improvements

### Scalability & Architecture
 
- **Vector Database:** Migrate to specialized vector databases for better performance at scale
- **Message Queues:** Implement asynchronous processing with message queues for scraping and embedding generation
- **Caching Layer:** Is it relevante for search ?

### Code Quality & Performance

#### Scraper Module
- **Error Handling:** Implement retry mechanisms with exponential backoff for failed HTTP requests
- **Concurrency:** Add multithreading/multiprocessing to parallelize page downloads
- **Robustness:** Handle edge cases (redirects, timeouts, malformed sitemaps)

#### Embedding Module
- **Deduplication:** Detect and skip duplicate content using content hashing
- **Model Optimization:** Benchmark different embedding models (e.g., all-mpnet-base-v2, multilingual models)
- **Batch Processing:** Process documents in batches to improve throughput and memory efficiency
- **HTML Cleaning:** Use specialized libraries (BeautifulSoup, html2text) for better text extraction
- **Incremental Updates:** Support updating existing embeddings without full reprocessing

#### API Module
- **Separation of Concerns:** Extract search logic into a dedicated service layer, separate from API routes
- **Testing:** Add comprehensive unit and integration tests for all endpoints
- **Validation:** Implement request/response validation with Pydantic models
- **Error Responses:** Return meaningful error messages with proper HTTP status codes
- **Performance:** Add query result caching and database connection pooling tuning

## Run
uv should be instaled [https://docs.astral.sh/uv/getting-started/installation/](https://docs.astral.sh/uv/getting-started/installation/).

```bash

export DATABASE_URL='postgresql://user:pass@localhost/db'

# Scrape website (optional - dataset directory already contains sample data) 
uv run scraper.py https://www.public.fr --max-pages 100
uv run scraper.py https://vsd.fr --max-pages 100

# Process and embed content
uv run embeddings/src/embeddings.py

# Start API server
uv run fastapi dev api/src/api.py  

curl -X POST "http://localhost:8000/v1/search" -H "Content-Type: application/json"  -d '{"q": "hallyday johny", "limit":2}' | jq "."
# Open the page search.html

```
