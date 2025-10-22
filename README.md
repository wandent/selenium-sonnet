# Selenium Web Crawler

A Python-based web crawler built with Selenium that respects robots.txt rules and preserves website hierarchy while extracting clean text content.

## Features

- ✅ **Command-line interface** for easy usage
- ✅ **Robots.txt compliance** - respects website crawling rules
- ✅ **Configurable parameters** - URL, max pages (including "ALL" mode), and delay
- ✅ **ALL mode crawling** - crawl entire sites with safety limits (1000 pages max)
- ✅ **Hierarchy preservation** - maintains original site structure
- ✅ **Markdown output** - clean content with comprehensive metadata and frontmatter
- ✅ **Link mapping** - complete sitemap of all discovered links
- ✅ **File downloads** - automatically downloads PDF, Word, and Excel files
- ✅ **Automatic cleanup** - removes previous crawl data before new runs
- ✅ **Comprehensive reporting** - detailed JSON reports with crawl statistics
- ✅ **Error handling** - robust error tracking and reporting

## Requirements

- Python 3.7 or higher
- Google Chrome browser
- ChromeDriver (automatically managed by Selenium)
- Internet connection

## Installation

1. **Clone the repository:**

   ```bash
   git clone <repository-url>
   cd selenium-sonnet
   ```

2. **Create a Python virtual environment:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

```bash
python crawler.py <URL>
```

### Advanced Usage

```bash
python crawler.py <URL> --max-pages <NUMBER> --delay <SECONDS>
```

### Parameters

- `URL` (required): The base URL to start crawling from
- `--max-pages`: Maximum number of pages to crawl (default: 10)
  - Use a positive integer to set a specific limit
  - Use `ALL` to crawl all discoverable pages (safety limit: 1000 pages)
- `--delay`: Delay between requests in seconds (default: 1.0)

### Examples

```bash
# Crawl a website with default settings
python crawler.py https://example.com

# Crawl up to 20 pages with 2-second delay
python crawler.py https://example.com --max-pages 20 --delay 2.0

# Quick crawl with minimal delay
python crawler.py https://blog.example.com --max-pages 5 --delay 0.5

# Crawl ALL discoverable pages (up to 1000 for safety)
python crawler.py https://example.com --max-pages ALL --delay 1

# Comprehensive site crawl with longer delay for politeness
python crawler.py https://docs.example.com --max-pages ALL --delay 2
```

## Output Structure

The crawler creates an output directory structure that mirrors the original website:

```text
output/
└── example.com/
    ├── index.md                 # Homepage content (Markdown)
    ├── about/
    │   └── index.md            # About page content (Markdown)
    ├── products/
    │   ├── index.md            # Products listing (Markdown)
    │   └── product1.md         # Individual product page (Markdown)
    ├── files/                   # Downloaded files directory
    │   ├── pdf/
    │   │   ├── report.pdf
    │   │   └── report.pdf.meta.md    # File metadata
    │   ├── word/
    │   │   ├── document.docx
    │   │   └── document.docx.meta.md
    │   └── excel/
    │       ├── data.xlsx
    │       └── data.xlsx.meta.md
    ├── report.json              # Crawl report
    └── sitemap.txt              # Site link map
```

### Output Files

- **Markdown files (`.md`)**: Clean content with comprehensive metadata, frontmatter, and links
- **report.json**: Comprehensive crawl report with statistics and errors
- **sitemap.txt**: Complete map of all links discovered during the crawl

## Markdown Format

Each crawled page is saved as a Markdown file with comprehensive metadata:

```markdown
---
title: "Page Title"
original_url: "https://example.com/page"
filename: "page.md"
scraping_date: "2025-10-01T18:32:43.242693"
content_type: "webpage"
description: "Page meta description if available"
links_found: 5
discovered_links:
  - "https://example.com/link1"
  - "https://example.com/link2"
tags:
  - "web-crawl"
  - "example.com"
---

# Page Title

**Source:** [https://example.com/page](https://example.com/page)
**Crawled:** 2025-10-01T18:32:43.242693
**Links found on this page:** 5

---

## Content

[Clean text content with paragraph breaks]

---

## Links Found on This Page

1. [https://example.com/link1](https://example.com/link1) - ✅ Crawled
2. [https://example.com/link2](https://example.com/link2) - 🔗 Discovered
```

## File Downloads

The crawler automatically detects and downloads the following file types:

- **PDF files** (`.pdf`)
- **Microsoft Word documents** (`.doc`, `.docx`)
- **Microsoft Excel spreadsheets** (`.xls`, `.xlsx`)

### File Organization

Downloaded files are organized in the `files/` directory:

- `files/pdf/` - PDF documents
- `files/word/` - Word documents
- `files/excel/` - Excel spreadsheets

### File Metadata

Each downloaded file gets a companion `.meta.md` file with information:

```markdown
---
title: "document.pdf"
original_url: "https://example.com/docs/document.pdf"
filename: "document.pdf"
file_path: "output/example.com/files/pdf/document.pdf"
download_date: "2025-10-03T14:30:45.123456"
content_type: "application/pdf"
file_size_bytes: 2048576
file_type: "pdf"
found_on_page: "https://example.com/downloads"
tags:
  - "file-download"
  - "pdf"
  - "example.com"
---

# Downloaded File: document.pdf

**Source URL:** [https://example.com/docs/document.pdf](https://example.com/docs/document.pdf)  
**Downloaded:** 2025-10-03T14:30:45.123456  
**File Size:** 2,048,576 bytes  
**Content Type:** application/pdf  
**File Type:** pdf  
**Found on Page:** [https://example.com/downloads](https://example.com/downloads)  

---

## File Information

This pdf file was automatically downloaded during the web crawling process.

**Local Path:** `output/example.com/files/pdf/document.pdf`
```

## Report Format

The `report.json` file contains detailed information about the crawling session:

```json
{
  "site_url": "https://example.com",
  "max_pages": 10,
  "delay": 1.0,
  "robots_txt_info": {
    "robots_url": "https://example.com/robots.txt",
    "crawl_delay": 0,
    "request_rate": null,
    "site_maps": []
  },
  "crawl_duration_seconds": 45.23,
  "pages_crawled": 8,
  "files_found": 12,
  "files_downloaded": 11,
  "file_types_found": {
    "pdf": 7,
    "word": 3,
    "excel": 2
  },
  "files_directory": "output/example.com/files",
  "output_folder": "output/example.com",
  "total_errors": 1,
  "errors": [
    {
      "type": "timeout",
      "url": "https://example.com/slow-page",
      "error": "Page load timeout",
      "timestamp": "2024-01-15T10:30:45.123456"
    }
  ],
  "crawl_completed": "2024-01-15T10:31:30.456789"
}
```

## Robots.txt Compliance

The crawler automatically:

1. Fetches and parses the website's `robots.txt` file
2. Respects `User-agent: *` directives
3. Honors `Disallow` rules
4. Considers `Crawl-delay` directives
5. Reports robots.txt information in the crawl report

## Error Handling

The crawler handles various types of errors gracefully:

- **Network timeouts**: Pages that take too long to load
- **WebDriver errors**: Browser-related issues
- **Robots.txt violations**: Blocked URLs
- **File system errors**: Permission or disk space issues
- **HTML parsing errors**: Malformed content

All errors are logged with timestamps and included in the final report.

## Testing

Run the test suite to verify the crawler functionality:

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python tests/test_crawler.py

# Run with coverage
python -m pytest tests/ --cov=crawler --cov-report=html
```

### Test Coverage

The test suite includes:

- **Unit tests**: Individual component testing
- **Integration tests**: End-to-end crawling scenarios
- **Error handling tests**: Various failure conditions
- **HTML parsing tests**: Text extraction validation

## Project Structure

```text
selenium-sonnet/
├── crawler.py              # Main crawler application
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── initial-prompt.md       # Original requirements
├── tests/
│   └── test_crawler.py     # Test suite
└── output/                 # Crawl output directory
    └── <domain>/           # Per-domain output folders
        ├── *.md            # Markdown content files with metadata
        ├── report.json     # Crawl report
        └── sitemap.txt     # Site link map
```

## Dependencies

- **selenium**: Web browser automation
- **beautifulsoup4**: HTML parsing and text extraction
- **lxml**: XML/HTML parser
- **requests**: HTTP library (used internally by other packages)

## Troubleshooting

### Common Issues

1. **ChromeDriver not found**
   - Solution: Selenium 4.x automatically manages ChromeDriver. Ensure Chrome browser is installed.

2. **Permission denied errors**
   - Solution: Check write permissions for the output directory.

3. **Timeout errors**
   - Solution: Increase delay between requests or check internet connection.

4. **Robots.txt blocking**
   - Solution: The crawler respects robots.txt by design. Check the site's crawling policy.

### Debug Mode

For debugging, you can modify the crawler to run in non-headless mode by commenting out the headless option in `setup_driver()`:

```python
# chrome_options.add_argument("--headless")  # Comment this line
```

## Performance Considerations

- **Memory Usage**: The crawler stores visited URLs in memory. For large sites, monitor memory consumption.
- **Disk Space**: Text files and reports are stored locally. Ensure adequate disk space.
- **Network Impact**: Respect the delay parameter to avoid overwhelming target servers.
- **Crawl Limits**: Set appropriate max-pages limits for large websites.

## Legal and Ethical Considerations

- Always respect websites' robots.txt files
- Use reasonable delays between requests
- Don't overwhelm servers with too many concurrent requests
- Respect copyright and terms of service
- Consider reaching out to website owners for permission on large-scale crawling

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is provided as-is for educational and research purposes. Please respect website terms of service and applicable laws when using this crawler.

## Support

For issues and questions:

1. Check the troubleshooting section
2. Review the test suite for usage examples
3. Create an issue in the repository with detailed information about your problem

---

**Note**: This crawler is designed for educational and research purposes. Always ensure you have permission to crawl websites and respect their terms of service and robots.txt directives.