#!/usr/bin/env python3
"""
Demo script for the Selenium Web Crawler
This script demonstrates the crawler functionality with a safe test site.
"""

import os
import sys
import subprocess
import time

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crawler import WebCrawler


def run_crawler_demo():
    """Run a demonstration of the crawler."""
    print("=" * 60)
    print("SELENIUM WEB CRAWLER DEMONSTRATION")
    print("=" * 60)
    print()
    
    # Test with a safe, public site
    test_url = "https://httpbin.org"
    max_pages = 3
    delay = 1.0
    
    print(f"Testing crawler with:")
    print(f"  URL: {test_url}")
    print(f"  Max Pages: {max_pages}")
    print(f"  Delay: {delay} seconds")
    print()
    
    try:
        # Create and run crawler
        crawler = WebCrawler(test_url, max_pages, delay)
        crawler.crawl()
        
        print()
        print("=" * 60)
        print("CRAWL RESULTS")
        print("=" * 60)
        print(f"Pages crawled: {crawler.pages_crawled}")
        print(f"Errors encountered: {len(crawler.errors)}")
        print(f"Output directory: {crawler.output_dir}")
        
        # Show output files
        if crawler.output_dir.exists():
            print(f"\nFiles created:")
            for file_path in crawler.output_dir.rglob("*"):
                if file_path.is_file():
                    print(f"  - {file_path.relative_to(crawler.output_dir)}")
                    
        print()
        print("Demo completed successfully!")
        
    except Exception as e:
        print(f"Demo failed: {e}")
        print("This might be due to:")
        print("- Missing Chrome browser")
        print("- Network connectivity issues")
        print("- Missing dependencies")
        print()
        print("Please ensure all requirements are installed:")
        print("pip install -r requirements.txt")


def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import selenium
        import bs4
        import lxml
        print("✓ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False


def main():
    """Main function."""
    print("Checking dependencies...")
    
    if not check_dependencies():
        return
    
    print()
    response = input("Run crawler demonstration? (y/N): ")
    
    if response.lower() in ['y', 'yes']:
        run_crawler_demo()
    else:
        print("Demo cancelled.")
        print()
        print("To run the crawler manually, use:")
        print("python crawler.py <URL> --max-pages <NUMBER> --delay <SECONDS>")
        print()
        print("Example:")
        print("python crawler.py https://example.com --max-pages 5 --delay 1.0")


if __name__ == "__main__":
    main()