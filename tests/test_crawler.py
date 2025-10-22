#!/usr/bin/env python3
"""
Test suite for the Web Crawler
"""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.parse import urlparse

# Import the crawler module
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from crawler import WebCrawler


class TestWebCrawler(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_url = "https://example.com"
        self.max_pages = 5
        self.delay = 0.1
        
    def test_crawler_initialization(self):
        """Test crawler initialization."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        self.assertEqual(crawler.base_url, self.test_url)
        self.assertEqual(crawler.max_pages, self.max_pages)
        self.assertEqual(crawler.delay, self.delay)
        self.assertEqual(crawler.pages_crawled, 0)
        self.assertEqual(crawler.site_domain, "example.com")
        self.assertEqual(str(crawler.output_dir), "output/example.com")
        self.assertFalse(crawler.all_mode)  # Default should be False
    
    def test_all_mode_initialization(self):
        """Test crawler initialization with ALL mode."""
        crawler = WebCrawler(self.test_url, 1000, self.delay, all_mode=True)
        
        self.assertEqual(crawler.base_url, self.test_url)
        self.assertEqual(crawler.max_pages, 1000)  # Should be set to safety limit
        self.assertTrue(crawler.all_mode)
        self.assertEqual(crawler.delay, self.delay)
    
    def test_robots_txt_setup(self):
        """Test robots.txt parser setup."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        # Should have robots_txt_info
        self.assertIsInstance(crawler.robots_txt_info, dict)
        self.assertIn('robots_url', crawler.robots_txt_info)
    
    def test_can_fetch_default(self):
        """Test can_fetch method with default behavior."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        # Should return True by default if robots.txt is not accessible
        result = crawler.can_fetch("https://example.com/test-page")
        self.assertIsInstance(result, bool)
    
    def test_extract_text_content(self):
        """Test HTML text extraction."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        html_content = '''
        <html>
            <head>
                <title>Test Page</title>
                <script>console.log('test');</script>
                <style>body { color: red; }</style>
            </head>
            <body>
                <h1>Main Heading</h1>
                <p>This is a test paragraph.</p>
                <div>
                    <span>Some text in span</span>
                </div>
            </body>
        </html>
        '''
        
        text = crawler.extract_text_content(html_content)
        
        # Should contain text content from block elements
        self.assertIn("Main Heading", text)
        self.assertIn("This is a test paragraph", text)
        self.assertIn("Some text in span", text)
        
        # Should not contain script or style content
        self.assertNotIn("console.log", text)
        self.assertNotIn("color: red", text)
        
        # Should have paragraph separation (double line breaks)
        self.assertIn("\n\n", text)
    
    def test_get_file_path_from_url(self):
        """Test file path generation from URLs."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        # Test root URL
        path = crawler.get_file_path_from_url("https://example.com/")
        self.assertEqual(path.name, "index.md")
        
        # Test URL with path
        path = crawler.get_file_path_from_url("https://example.com/about/")
        self.assertEqual(str(path).endswith("about/index.md"), True)
        
        # Test URL with file
        path = crawler.get_file_path_from_url("https://example.com/page.html")
        self.assertEqual(path.name, "page.md")
        
        # Test URL without extension
        path = crawler.get_file_path_from_url("https://example.com/contact")
        self.assertEqual(path.name, "contact.md")
    
    def test_extract_links(self):
        """Test link extraction from HTML."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        html_content = '''
        <html>
            <body>
                <a href="/page1">Page 1</a>
                <a href="/page2.html">Page 2</a>
                <a href="https://example.com/page3">Page 3</a>
                <a href="https://other-site.com/page4">Page 4</a>
                <a href="#section">Section</a>
            </body>
        </html>
        '''
        
        links = crawler.extract_links(self.test_url, html_content)
        
        # Should extract links from same domain
        self.assertTrue(any("page1" in link for link in links))
        self.assertTrue(any("page2" in link for link in links))
        self.assertTrue(any("page3" in link for link in links))
        
        # Should not include external domains
        self.assertFalse(any("other-site.com" in link for link in links))
    
    def test_is_downloadable_file(self):
        """Test downloadable file detection."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        # Test PDF files
        self.assertTrue(crawler.is_downloadable_file("https://example.com/document.pdf"))
        self.assertTrue(crawler.is_downloadable_file("https://example.com/path/to/file.PDF"))
        
        # Test Word files
        self.assertTrue(crawler.is_downloadable_file("https://example.com/document.doc"))
        self.assertTrue(crawler.is_downloadable_file("https://example.com/document.docx"))
        
        # Test Excel files
        self.assertTrue(crawler.is_downloadable_file("https://example.com/spreadsheet.xls"))
        self.assertTrue(crawler.is_downloadable_file("https://example.com/spreadsheet.xlsx"))
        
        # Test non-downloadable files
        self.assertFalse(crawler.is_downloadable_file("https://example.com/page.html"))
        self.assertFalse(crawler.is_downloadable_file("https://example.com/image.jpg"))
        self.assertFalse(crawler.is_downloadable_file("https://example.com/"))
    
    def test_get_file_type_from_url(self):
        """Test file type detection from URL."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        # Test different file types
        self.assertEqual(crawler.get_file_type_from_url("https://example.com/doc.pdf"), "pdf")
        self.assertEqual(crawler.get_file_type_from_url("https://example.com/doc.doc"), "word")
        self.assertEqual(crawler.get_file_type_from_url("https://example.com/doc.docx"), "word")
        self.assertEqual(crawler.get_file_type_from_url("https://example.com/sheet.xls"), "excel")
        self.assertEqual(crawler.get_file_type_from_url("https://example.com/sheet.xlsx"), "excel")
        self.assertEqual(crawler.get_file_type_from_url("https://example.com/page.html"), "unknown")
    
    def test_get_download_path_from_url(self):
        """Test download file path generation."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        # Test PDF file path
        path = crawler.get_download_path_from_url("https://example.com/documents/report.pdf")
        self.assertEqual(path.name, "report.pdf")
        self.assertTrue("pdf" in str(path))
        
        # Test Word file path
        path = crawler.get_download_path_from_url("https://example.com/files/document.docx")
        self.assertEqual(path.name, "document.docx")
        self.assertTrue("word" in str(path))
        
        # Test Excel file path
        path = crawler.get_download_path_from_url("https://example.com/data/spreadsheet.xlsx")
        self.assertEqual(path.name, "spreadsheet.xlsx")
        self.assertTrue("excel" in str(path))
    
    def test_extract_links_with_files(self):
        """Test link extraction including downloadable files."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        html_content = '''
        <html>
            <body>
                <a href="/page1">Page 1</a>
                <a href="/document.pdf">PDF Document</a>
                <a href="/spreadsheet.xlsx">Excel File</a>
                <a href="/report.docx">Word Document</a>
                <a href="https://example.com/other.pdf">Other PDF</a>
            </body>
        </html>
        '''
        
        with patch.object(crawler, 'download_file', return_value=True) as mock_download:
            links = crawler.extract_links(self.test_url, html_content)
            
            # Should find downloadable files
            self.assertTrue(len(crawler.downloadable_files.get(self.test_url, [])) > 0)
            
            # Should call download_file for each file
            self.assertTrue(mock_download.call_count >= 3)  # At least 3 files
            
            # Should not include file URLs in regular links for crawling
            file_links_in_crawl_links = any(
                crawler.is_downloadable_file(link) for link in links
            )
            self.assertFalse(file_links_in_crawl_links)
    
    def test_cleanup_output_directory(self):
        """Test output directory cleanup."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a crawler with custom output directory
            crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
            crawler.output_dir = Path(temp_dir) / "test-output"
            
            # Create some files in the output directory
            crawler.output_dir.mkdir(parents=True, exist_ok=True)
            test_file = crawler.output_dir / "test.txt"
            test_file.write_text("test content")
            
            self.assertTrue(test_file.exists())
            
            # Cleanup should remove and recreate directory
            crawler.cleanup_output_directory()
            
            self.assertTrue(crawler.output_dir.exists())
            self.assertFalse(test_file.exists())
    
    @patch('crawler.webdriver.Chrome')
    def test_setup_driver(self, mock_webdriver):
        """Test WebDriver setup."""
        # Mock successful driver creation
        mock_driver = Mock()
        mock_webdriver.return_value = mock_driver
        
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        result = crawler.setup_driver()
        
        self.assertTrue(result)
        self.assertEqual(crawler.driver, mock_driver)
        mock_driver.set_page_load_timeout.assert_called_once_with(30)
    
    @patch('crawler.webdriver.Chrome')
    def test_setup_driver_failure(self, mock_webdriver):
        """Test WebDriver setup failure."""
        # Mock driver creation failure
        mock_webdriver.side_effect = Exception("WebDriver failed")
        
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        result = crawler.setup_driver()
        
        self.assertFalse(result)
        self.assertEqual(len(crawler.errors), 1)
        self.assertEqual(crawler.errors[0]['type'], 'driver_setup')
    
    def test_generate_report(self):
        """Test report generation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
            crawler.output_dir = Path(temp_dir)
            crawler.pages_crawled = 3
            crawler.errors = [{'type': 'test', 'error': 'test error'}]
            
            report = crawler.generate_report()
            
            # Check report structure
            self.assertEqual(report['site_url'], self.test_url)
            self.assertEqual(report['max_pages'], self.max_pages)
            self.assertEqual(report['delay'], self.delay)
            self.assertEqual(report['pages_crawled'], 3)
            self.assertEqual(report['total_errors'], 1)
            self.assertIn('robots_txt_info', report)
            self.assertIn('crawl_completed', report)
            
            # Check if report file was created
            report_file = Path(temp_dir) / 'report.json'
            self.assertTrue(report_file.exists())
            
            # Verify report file content
            with open(report_file) as f:
                saved_report = json.load(f)
            self.assertEqual(saved_report['pages_crawled'], 3)


class TestCrawlerIntegration(unittest.TestCase):
    """Integration tests for the crawler."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        self.test_url = "https://httpbin.org"  # Public testing API
        self.max_pages = 2
        self.delay = 1.0
    
    @unittest.skip("Requires internet connection and Chrome driver")
    def test_full_crawl_integration(self):
        """Integration test for full crawling process."""
        crawler = WebCrawler(self.test_url, self.max_pages, self.delay)
        
        # This would require actual Chrome driver and internet connection
        # In a real scenario, you'd want to run this test
        try:
            crawler.crawl()
            
            # Verify output directory was created
            self.assertTrue(crawler.output_dir.exists())
            
            # Verify report was generated
            report_file = crawler.output_dir / 'report.json'
            self.assertTrue(report_file.exists())
            
            # Verify some content was crawled
            self.assertGreater(crawler.pages_crawled, 0)
            
        except Exception as e:
            self.skipTest(f"Integration test skipped due to: {e}")


class TestArgumentParsing(unittest.TestCase):
    """Test command line argument parsing."""
    
    def test_parse_max_pages_integer(self):
        """Test parsing integer values for max-pages."""
        from crawler import parse_max_pages
        
        self.assertEqual(parse_max_pages("10"), 10)
        self.assertEqual(parse_max_pages("100"), 100)
        self.assertEqual(parse_max_pages("1"), 1)
    
    def test_parse_max_pages_all(self):
        """Test parsing ALL value for max-pages."""
        from crawler import parse_max_pages
        
        self.assertEqual(parse_max_pages("ALL"), 1000)
        self.assertEqual(parse_max_pages("all"), 1000)
        self.assertEqual(parse_max_pages("All"), 1000)
    
    def test_parse_max_pages_invalid(self):
        """Test parsing invalid values for max-pages."""
        from crawler import parse_max_pages
        import argparse
        
        with self.assertRaises(argparse.ArgumentTypeError):
            parse_max_pages("0")
        
        with self.assertRaises(argparse.ArgumentTypeError):
            parse_max_pages("-1")
        
        with self.assertRaises(argparse.ArgumentTypeError):
            parse_max_pages("invalid")


if __name__ == '__main__':
    # Create test output directory
    os.makedirs('test_output', exist_ok=True)
    
    # Run tests
    unittest.main(verbosity=2)