CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS articles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), 
    url Text, 
    content TEXT, 
    embedding VECTOR(384)
);

