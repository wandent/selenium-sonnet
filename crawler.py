#!/usr/bin/env python3
"""
Web Crawler using Selenium
Author: GitHub Copilot
Description: A command-line web crawler that respects robots.txt and preserves site hierarchy
"""

import argparse
import json
import os
import re
import shutil
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set, Optional
from urllib.parse import urljoin, urlparse, unquote
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException


class WebCrawler:
    def __init__(self, base_url: str, max_pages: int, delay: float):
        """Initialize the web crawler."""
        self.base_url = base_url.rstrip('/')
        self.max_pages = max_pages
        self.delay = delay
        self.visited_urls: Set[str] = set()
        self.to_visit: List[str] = [base_url]
        self.pages_crawled = 0
        self.errors: List[Dict] = []
        self.start_time = None
        self.end_time = None
        self.robots_txt_info = {}
        self.driver = None
        
        # Parse base URL for output directory
        parsed_url = urlparse(base_url)
        self.site_domain = parsed_url.netloc
        self.output_dir = Path(f"output/{self.site_domain}")
        
        # Setup robots.txt parser
        self.setup_robots_parser()
        
    def setup_robots_parser(self):
        """Setup robots.txt parser for the site."""
        try:
            robots_url = urljoin(self.base_url, '/robots.txt')
            self.rp = RobotFileParser()
            self.rp.set_url(robots_url)
            self.rp.read()
            
            # Extract robots.txt information
            self.robots_txt_info = {
                'robots_url': robots_url,
                'crawl_delay': self.rp.crawl_delay('*') or 0,
                'request_rate': self.rp.request_rate('*'),
                'site_maps': self.rp.site_maps() or []
            }
            
        except Exception as e:
            self.robots_txt_info = {
                'error': f"Could not fetch robots.txt: {str(e)}",
                'robots_url': urljoin(self.base_url, '/robots.txt')
            }
    
    def can_fetch(self, url: str) -> bool:
        """Check if URL can be fetched according to robots.txt."""
        try:
            return self.rp.can_fetch('*', url)
        except:
            return True  # If robots.txt is not available, allow crawling
    
    def setup_driver(self):
        """Setup Selenium WebDriver."""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_page_load_timeout(30)
            return True
        except Exception as e:
            self.errors.append({
                'type': 'driver_setup',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
            return False
    
    def cleanup_output_directory(self):
        """Remove existing output directory for the site."""
        if self.output_dir.exists():
            try:
                shutil.rmtree(self.output_dir)
                print(f"Removed existing output directory: {self.output_dir}")
            except Exception as e:
                self.errors.append({
                    'type': 'cleanup',
                    'error': f"Could not remove output directory: {str(e)}",
                    'timestamp': datetime.now().isoformat()
                })
        
        # Create fresh output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def extract_text_content(self, html_content: str) -> str:
        """Extract text content from HTML, removing tags and scripts, preserving paragraph structure."""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "meta", "link"]):
                script.decompose()
            
            # Get text with paragraph separation
            # Find all text-containing elements that should be treated as separate blocks
            block_elements = soup.find_all(['p', 'div', 'section', 'article', 'header', 'footer', 
                                          'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'blockquote'])
            
            paragraphs = []
            for element in block_elements:
                # Get text from this element only (not nested elements)
                text = element.get_text(separator=' ', strip=True)
                if text and len(text.strip()) > 0:
                    # Clean up extra whitespace
                    cleaned_text = ' '.join(text.split())
                    if cleaned_text not in paragraphs:  # Avoid duplicates
                        paragraphs.append(cleaned_text)
            
            # If no block elements found, fall back to basic text extraction
            if not paragraphs:
                text = soup.get_text()
                lines = (line.strip() for line in text.splitlines())
                chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
                paragraphs = [chunk for chunk in chunks if chunk]
            
            # Join paragraphs with double line breaks
            return '\n\n'.join(paragraphs)
            
        except Exception as e:
            self.errors.append({
                'type': 'text_extraction',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
            return ""
    
    def get_file_path_from_url(self, url: str) -> Path:
        """Generate file path from URL preserving hierarchy."""
        parsed_url = urlparse(url)
        path = unquote(parsed_url.path)
        
        # Remove leading slash
        if path.startswith('/'):
            path = path[1:]
        
        # If path is empty or ends with /, treat as index
        if not path or path.endswith('/'):
            path = path + 'index.html'
        
        # If no extension, assume HTML
        if '.' not in Path(path).name:
            path = path + '.html'
        
        # Convert to .txt extension
        path = Path(path)
        txt_path = path.with_suffix('.txt')
        
        return self.output_dir / txt_path
    
    def save_page_content(self, url: str, content: str):
        """Save page content to file maintaining directory structure."""
        try:
            file_path = self.get_file_path_from_url(url)
            
            # Create directory if it doesn't exist
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Extract text content
            text_content = self.extract_text_content(content)
            
            # Write to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"URL: {url}\n")
                f.write(f"Crawled: {datetime.now().isoformat()}\n")
                f.write("-" * 50 + "\n\n")
                f.write(text_content)
            
            print(f"Saved: {file_path}")
            
        except Exception as e:
            self.errors.append({
                'type': 'save_content',
                'url': url,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
    
    def extract_links(self, current_url: str, page_source: str) -> List[str]:
        """Extract links from page source."""
        links = []
        try:
            soup = BeautifulSoup(page_source, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                absolute_url = urljoin(current_url, href)
                
                # Only include links from the same domain
                if urlparse(absolute_url).netloc == self.site_domain:
                    # Remove fragment identifiers
                    absolute_url = absolute_url.split('#')[0]
                    if absolute_url not in self.visited_urls and absolute_url not in self.to_visit:
                        links.append(absolute_url)
            
        except Exception as e:
            self.errors.append({
                'type': 'link_extraction',
                'url': current_url,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
        
        return links
    
    def crawl_page(self, url: str) -> bool:
        """Crawl a single page."""
        try:
            if not self.can_fetch(url):
                print(f"Robots.txt disallows crawling: {url}")
                return False
            
            print(f"Crawling: {url}")
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Get page source
            page_source = self.driver.page_source
            
            # Save content
            self.save_page_content(url, page_source)
            
            # Extract links for further crawling
            new_links = self.extract_links(url, page_source)
            self.to_visit.extend(new_links)
            
            self.pages_crawled += 1
            return True
            
        except TimeoutException:
            self.errors.append({
                'type': 'timeout',
                'url': url,
                'error': 'Page load timeout',
                'timestamp': datetime.now().isoformat()
            })
            return False
        except WebDriverException as e:
            self.errors.append({
                'type': 'webdriver',
                'url': url,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
            return False
        except Exception as e:
            self.errors.append({
                'type': 'general',
                'url': url,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
            return False
    
    def generate_report(self):
        """Generate crawling report."""
        report = {
            'site_url': self.base_url,
            'max_pages': self.max_pages,
            'delay': self.delay,
            'robots_txt_info': self.robots_txt_info,
            'crawl_duration_seconds': (self.end_time - self.start_time).total_seconds() if self.start_time and self.end_time else 0,
            'pages_crawled': self.pages_crawled,
            'output_folder': str(self.output_dir),
            'total_errors': len(self.errors),
            'errors': self.errors,
            'crawl_completed': datetime.now().isoformat()
        }
        
        report_path = self.output_dir / 'report.json'
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            print(f"Report saved: {report_path}")
        except Exception as e:
            print(f"Error saving report: {e}")
        
        return report
    
    def crawl(self):
        """Main crawling method."""
        print(f"Starting crawl of {self.base_url}")
        print(f"Max pages: {self.max_pages}, Delay: {self.delay}s")
        
        self.start_time = datetime.now()
        
        # Setup
        if not self.setup_driver():
            print("Failed to setup WebDriver")
            return
        
        self.cleanup_output_directory()
        
        try:
            # Crawl pages
            while self.to_visit and self.pages_crawled < self.max_pages:
                url = self.to_visit.pop(0)
                
                if url in self.visited_urls:
                    continue
                
                self.visited_urls.add(url)
                self.crawl_page(url)
                
                # Respect delay
                if self.delay > 0:
                    time.sleep(self.delay)
        
        finally:
            if self.driver:
                self.driver.quit()
            
            self.end_time = datetime.now()
            
            # Generate report
            report = self.generate_report()
            
            print(f"\nCrawling completed!")
            print(f"Pages crawled: {self.pages_crawled}")
            print(f"Total errors: {len(self.errors)}")
            print(f"Output directory: {self.output_dir}")


def main():
    """Main function to handle command line arguments."""
    parser = argparse.ArgumentParser(description='Web Crawler using Selenium')
    parser.add_argument('url', help='Base URL to crawl')
    parser.add_argument('--max-pages', type=int, default=10, help='Maximum number of pages to crawl')
    parser.add_argument('--delay', type=float, default=1.0, help='Delay between requests in seconds')
    
    args = parser.parse_args()
    
    # Validate URL
    parsed_url = urlparse(args.url)
    if not parsed_url.scheme or not parsed_url.netloc:
        print("Error: Invalid URL. Please provide a valid URL with http:// or https://")
        return
    
    # Create and run crawler
    crawler = WebCrawler(args.url, args.max_pages, args.delay)
    crawler.crawl()


if __name__ == "__main__":
    main()