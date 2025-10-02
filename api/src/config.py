import os
from sentence_transformers import SentenceTransformer

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL')

# Connection pool settings
DB_POOL_MIN_CONN = 1
DB_POOL_MAX_CONN = 2

# Model configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# CORS configuration
CORS_ALLOW_ORIGINS = ["*"]
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_METHODS = ["*"]
CORS_ALLOW_HEADERS = ["*"]

# Initialize the model once at module load
model = SentenceTransformer(EMBEDDING_MODEL)
