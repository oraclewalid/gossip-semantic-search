import argparse
from sentence_transformers import SentenceTransformer
import os
import psycopg2
import re
from psycopg2.extras import execute_values
from contextlib import contextmanager
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# to pub in config
DATASET_PATH = 'dataset'

def clean_html_js(text):
    # Remove script and style tags and their content
    text = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', text, flags=re.DOTALL | re.IGNORECASE)
    # Remove all HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    return text

@contextmanager
def get_database_connection():
    database_url = os.getenv('DATABASE_URL')
    connection = psycopg2.connect(database_url)
    try:
        yield connection
    finally:
        connection.close()

@contextmanager
def get_cursor(connection):
    cursor = connection.cursor()
    try:
        yield cursor
    finally:
        cursor.close()

def setup_database(cursor):
    cursor.execute('TRUNCATE  articles')

def load_documents(dataset_path):
    pages = os.listdir(dataset_path)

    docs = [
        clean_html_js(open(os.path.join(dataset_path, page), 'r', encoding='utf-8').read())
        for page in pages
        if os.path.isfile(os.path.join(dataset_path, page))
    ]

    return pages, docs

def generate_embeddings(docs):
    """Generate embeddings for documents using the sentence transformer model"""
    model = SentenceTransformer("all-MiniLM-L6-v2")
    return model.encode(docs)

def main():

    parser = argparse.ArgumentParser(description='Process HTML files, generate embeddings, and store them in PostgreSQL')
    parser.add_argument('--intput', '-o', default='dataset', help='Output directory (default: dataset)')
    
    args = parser.parse_args()

    with get_database_connection() as connection:
        logging.info(f"Database connection established: {connection.info.dbname}@{connection.info.host}:{connection.info.port}")
        with get_cursor(connection) as cursor:
            setup_database(cursor)

            pages, docs = load_documents(args.intput)
            embeddings = generate_embeddings(docs)

            bulk_insert(cursor, pages, docs, embeddings)

            connection.commit()

def bulk_insert(cursor, urls, docs, embeddings):    
    rows = [
        (url, doc, emb.tolist() if hasattr(emb, "tolist") else emb)
        for url, doc, emb in zip(urls, docs, embeddings)
    ]

    insert_query = """
        INSERT INTO articles (url, content, embedding)
        VALUES %s
    """

    execute_values(cursor, insert_query, rows)
if __name__ == "__main__":
    main()
