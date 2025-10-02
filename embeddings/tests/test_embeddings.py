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

    def test_load_documents_filters_subdirectories(self):
        """Test that load_documents only loads files and ignores subdirectories"""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, 'page1.html')
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write('<html><body>Test</body></html>')

            subdir = os.path.join(tmpdir, 'subdir')
            os.makedirs(subdir)

            subfile = os.path.join(subdir, 'page2.html')
            with open(subfile, 'w', encoding='utf-8') as f:
                f.write('<html><body>Should be ignored</body></html>')

            pages, docs = load_documents(tmpdir)

            assert len(pages) == 1
            assert len(docs) == 1
            assert pages[0] == 'page1.html'
            assert 'subdir' not in pages
