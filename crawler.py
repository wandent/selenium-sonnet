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
import sys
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
    def __init__(self, base_url: str, max_pages: int, delay: float, all_mode: bool = False):
        """Initialize the web crawler."""
        self.base_url = base_url.rstrip('/')
        self.max_pages = max_pages
        self.delay = delay
        self.all_mode = all_mode
        self.visited_urls: Set[str] = set()
        self.to_visit: List[str] = [base_url]
        self.pages_crawled = 0
        self.errors: List[Dict] = []
        self.start_time = None
        self.end_time = None
        self.robots_txt_info = {}
        self.driver = None
        self.discovered_links: Dict[str, List[str]] = {}  # Maps page URL to list of links found on that page
        self.all_links: Set[str] = set()  # All unique links discovered
        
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
    
    def extract_page_title(self, html_content: str) -> str:
        """Extract page title from HTML."""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            title_tag = soup.find('title')
            if title_tag:
                return title_tag.get_text().strip()
            
            # Fallback to first h1 tag
            h1_tag = soup.find('h1')
            if h1_tag:
                return h1_tag.get_text().strip()
            
            return "Untitled Page"
        except Exception:
            return "Untitled Page"
    
    def extract_page_description(self, html_content: str) -> str:
        """Extract page description from HTML meta tags."""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Try meta description first
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc and meta_desc.get('content'):
                return meta_desc.get('content').strip()
            
            # Try og:description
            og_desc = soup.find('meta', attrs={'property': 'og:description'})
            if og_desc and og_desc.get('content'):
                return og_desc.get('content').strip()
            
            # Try twitter:description
            twitter_desc = soup.find('meta', attrs={'name': 'twitter:description'})
            if twitter_desc and twitter_desc.get('content'):
                return twitter_desc.get('content').strip()
            
            return ""
        except Exception:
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
        
        # Convert to .md extension for markdown
        path = Path(path)
        md_path = path.with_suffix('.md')
        
        return self.output_dir / md_path
    
    def save_page_content(self, url: str, content: str):
        """Save page content as markdown with comprehensive metadata."""
        try:
            file_path = self.get_file_path_from_url(url)
            
            # Create directory if it doesn't exist
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Extract text content and get page info
            text_content = self.extract_text_content(content)
            page_title = self.extract_page_title(content)
            page_description = self.extract_page_description(content)
            links_on_page = self.discovered_links.get(url, [])
            
            # Generate markdown content with frontmatter
            crawl_date = datetime.now().isoformat()
            
            # Write markdown file
            with open(file_path, 'w', encoding='utf-8') as f:
                # YAML frontmatter with metadata
                f.write("---\n")
                f.write(f"title: \"{page_title}\"\n")
                f.write(f"original_url: \"{url}\"\n")
                f.write(f"filename: \"{file_path.name}\"\n")
                f.write(f"scraping_date: \"{crawl_date}\"\n")
                f.write(f"content_type: \"webpage\"\n")
                if page_description:
                    f.write(f"description: \"{page_description}\"\n")
                f.write(f"links_found: {len(links_on_page)}\n")
                if links_on_page:
                    f.write("discovered_links:\n")
                    for link in sorted(links_on_page)[:10]:  # Limit to first 10 links to avoid huge metadata
                        f.write(f"  - \"{link}\"\n")
                    if len(links_on_page) > 10:
                        f.write(f"  # ... and {len(links_on_page) - 10} more links\n")
                f.write("tags:\n")
                f.write("  - \"web-crawl\"\n")
                f.write(f"  - \"{urlparse(url).netloc}\"\n")
                f.write("---\n\n")
                
                # Main content
                f.write(f"# {page_title}\n\n")
                f.write(f"**Source:** [{url}]({url})  \n")
                f.write(f"**Crawled:** {crawl_date}  \n")
                f.write(f"**Links found on this page:** {len(links_on_page)}\n\n")
                
                if page_description:
                    f.write(f"**Description:** {page_description}\n\n")
                
                f.write("---\n\n")
                f.write("## Content\n\n")
                f.write(text_content)
                
                # Add links section if there are links
                if links_on_page:
                    f.write("\n\n---\n\n")
                    f.write("## Links Found on This Page\n\n")
                    for i, link in enumerate(sorted(links_on_page), 1):
                        status = "✅ Crawled" if link in self.visited_urls else "🔗 Discovered"
                        f.write(f"{i}. [{link}]({link}) - {status}\n")
            
            print(f"Saved: {file_path}")
            
        except Exception as e:
            self.errors.append({
                'type': 'save_content',
                'url': url,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
    
    def extract_links(self, current_url: str, page_source: str) -> List[str]:
        """Extract links from page source and store them in the sitemap."""
        links = []
        all_page_links = []
        try:
            soup = BeautifulSoup(page_source, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                absolute_url = urljoin(current_url, href)
                
                # Store all links found on this page (for sitemap)
                if urlparse(absolute_url).netloc == self.site_domain:
                    # Remove fragment identifiers for consistency
                    clean_url = absolute_url.split('#')[0]
                    all_page_links.append(clean_url)
                    self.all_links.add(clean_url)
                    
                    # Only include new links for crawling
                    if clean_url not in self.visited_urls and clean_url not in self.to_visit:
                        links.append(clean_url)
            
            # Store all links found on this page
            self.discovered_links[current_url] = list(set(all_page_links))  # Remove duplicates
            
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
            'all_mode': self.all_mode,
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
    
    def generate_sitemap(self):
        """Generate sitemap file with all discovered links."""
        sitemap_path = self.output_dir / 'sitemap.txt'
        try:
            with open(sitemap_path, 'w', encoding='utf-8') as f:
                f.write(f"SITEMAP FOR {self.base_url}\n")
                f.write(f"Generated: {datetime.now().isoformat()}\n")
                f.write(f"Total unique links discovered: {len(self.all_links)}\n")
                f.write(f"Pages crawled: {self.pages_crawled}\n")
                f.write("=" * 80 + "\n\n")
                
                # Section 1: All unique links discovered (sorted)
                f.write("ALL UNIQUE LINKS DISCOVERED:\n")
                f.write("-" * 40 + "\n")
                sorted_links = sorted(self.all_links)
                for i, link in enumerate(sorted_links, 1):
                    f.write(f"{i:4d}. {link}\n")
                
                f.write("\n" + "=" * 80 + "\n\n")
                
                # Section 2: Links organized by source page
                f.write("LINKS BY SOURCE PAGE:\n")
                f.write("-" * 40 + "\n")
                for source_url, links_found in self.discovered_links.items():
                    f.write(f"\nFROM: {source_url}\n")
                    f.write(f"Found {len(links_found)} links:\n")
                    for link in sorted(links_found):
                        status = "✓ CRAWLED" if link in self.visited_urls else "○ DISCOVERED"
                        f.write(f"  {status}: {link}\n")
                
                f.write("\n" + "=" * 80 + "\n\n")
                
                # Section 3: Summary statistics
                f.write("CRAWL STATISTICS:\n")
                f.write("-" * 40 + "\n")
                f.write(f"Base URL: {self.base_url}\n")
                f.write(f"Total unique links discovered: {len(self.all_links)}\n")
                f.write(f"Pages actually crawled: {self.pages_crawled}\n")
                f.write(f"Pages discovered but not crawled: {len(self.all_links) - self.pages_crawled}\n")
                completion_rate = (self.pages_crawled / len(self.all_links) * 100) if len(self.all_links) > 0 else 100.0
                f.write(f"Crawl completion rate: {completion_rate:.1f}%\n")
                crawl_mode = "ALL (with 1000 page safety limit)" if self.all_mode else str(self.max_pages)
                f.write(f"Max pages limit: {crawl_mode}\n")
                f.write(f"Delay between requests: {self.delay}s\n")
                f.write(f"Total errors encountered: {len(self.errors)}\n")
            
            print(f"Sitemap saved: {sitemap_path}")
            
        except Exception as e:
            self.errors.append({
                'type': 'sitemap_generation',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
            print(f"Error generating sitemap: {e}")
    
    def crawl(self):
        """Main crawling method."""
        mode_description = "ALL pages (safety limit: 1000)" if self.all_mode else str(self.max_pages)
        print(f"Starting crawl of {self.base_url}")
        print(f"Max pages: {mode_description}, Delay: {self.delay}s")
        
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
                success = self.crawl_page(url)
                
                # In ALL mode, provide progress updates every 10 pages
                if self.all_mode and self.pages_crawled % 10 == 0:
                    print(f"Progress: {self.pages_crawled} pages crawled, {len(self.to_visit)} pages remaining in queue")
                
                # Respect delay
                if self.delay > 0:
                    time.sleep(self.delay)
        
        finally:
            if self.driver:
                self.driver.quit()
            
            self.end_time = datetime.now()
            
            # Generate report and sitemap
            report = self.generate_report()
            self.generate_sitemap()
            
            print(f"\nCrawling completed!")
            print(f"Pages crawled: {self.pages_crawled}")
            print(f"Links discovered: {len(self.all_links)}")
            print(f"Total errors: {len(self.errors)}")
            print(f"Output directory: {self.output_dir}")


def parse_max_pages(value):
    """Parse max-pages argument, supporting 'ALL' or integer values."""
    if value.upper() == 'ALL':
        return 1000  # Safety limit for ALL mode
    try:
        pages = int(value)
        if pages <= 0:
            raise argparse.ArgumentTypeError("max-pages must be a positive integer or 'ALL'")
        return pages
    except ValueError:
        raise argparse.ArgumentTypeError("max-pages must be a positive integer or 'ALL'")


def main():
    """Main function to handle command line arguments."""
    parser = argparse.ArgumentParser(description='Web Crawler using Selenium')
    parser.add_argument('url', help='Base URL to crawl')
    parser.add_argument('--max-pages', type=parse_max_pages, default=10, 
                       help='Maximum number of pages to crawl (positive integer or "ALL" for unlimited up to 1000)')
    parser.add_argument('--delay', type=float, default=1.0, help='Delay between requests in seconds')
    
    args = parser.parse_args()
    
    # Validate URL
    parsed_url = urlparse(args.url)
    if not parsed_url.scheme or not parsed_url.netloc:
        print("Error: Invalid URL. Please provide a valid URL with http:// or https://")
        return
    
    # Determine if ALL mode was used
    all_mode = len(sys.argv) > 1 and any('ALL' in arg.upper() for arg in sys.argv)
    
    # Create and run crawler
    crawler = WebCrawler(args.url, args.max_pages, args.delay, all_mode=all_mode)
    crawler.crawl()


if __name__ == "__main__":
    main()