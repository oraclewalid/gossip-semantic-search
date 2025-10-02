from typing import Iterator
import requests
import argparse
from usp.tree import sitemap_tree_for_homepage, sitemap_from_str
#from usp.page import SitemapPage
import pandas as  pd
import logging

def get_sitemaps_from_index(sitemap_index_url) :

    tree = sitemap_tree_for_homepage(sitemap_index_url)
    pages = tree.all_pages()
    data = [page.to_dict() for page in pages]
    pages_df = pd.DataFrame(pd.json_normalize(data))
    return pages_df

def download_pages(urls: Iterator[str], output_dir: str, delay: float):
    import os
    import time

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for url in urls:
        try:
            headers = {'User-Agent': 'curl/8.7.1', 'Accept': '*/*'}
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            filename = os.path.join(output_dir, url.replace("http://", "").replace("https://", "").replace("/", "_") + ".html")
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(response.text)
            logging.info(f"Downloaded {url} to {filename}")
        except requests.RequestException as e:
            logging.warning(f"Failed to download {url}: {e}")
        time.sleep(delay)

def main():
    parser = argparse.ArgumentParser(description='Web scraper using sitemap.xml')
    parser.add_argument('url', help='Base URL of the website to scrape')
    parser.add_argument('--output', '-o', default='dataset', help='Output directory (default: dataset)')
    parser.add_argument('--delay', '-d', type=float, default=1.0, help='Delay between requests in seconds (default: 1.0)')
    parser.add_argument('--max-pages', '-m', type=int, default=100, help='Maximum number of pages to scrape')
    
    args = parser.parse_args()
    pages_df = get_sitemaps_from_index(args.url)
    download_pages(pages_df["url"].to_list()[:args.max_pages], args.output, args.delay)

if __name__ == "__main__":
    main()