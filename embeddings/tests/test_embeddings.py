import pytest
import os
import tempfile
from embeddings.src.embeddings import load_documents, clean_html_js


class TestLoadDocuments:
    """Tests for load_documents function"""

    def test_load_documents_with_valid_html_files(self):
        """Test loading valid HTML files from a directory"""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_files = {
                'page1.html': '<html><body><h1>Page 1</h1><p>Content 1</p></body></html>',
                'page2.html': '<html><body><h1>Page 2</h1><p>Content 2</p></body></html>',
            }

            for filename, content in test_files.items():
                filepath = os.path.join(tmpdir, filename)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)

            pages, docs = load_documents(tmpdir)

            assert len(pages) == 2
            assert len(docs) == 2
            assert 'page1.html' in pages
            assert 'page2.html' in pages
            assert 'Page 1' in docs[pages.index('page1.html')]
            assert 'Content 1' in docs[pages.index('page1.html')]
