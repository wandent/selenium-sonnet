Create a crawler application using the python library selenium
Refer to the documentation at https://www.selenium.dev/documentation/ for instructions on how to use it. 

## Requirements

### Core Functionality

- The crawler is supposed to run over a command line interface.
- The crawler should respect the robots.txt file and report compliance information.
- It should receive as parameters:
  - The URL of the site to crawl
  - The maximum number of pages (support both integer values and "ALL" for unlimited crawling with safety limits)
  - The delay between requests in seconds
- The content captured should be stored in the folder `output/site-url` where site-url is the root domain.

### Content Processing & Storage

- Remove HTML tags and extract clean text content while preserving paragraph structure with proper line breaks.
- Store content as **Markdown files (.md)** with comprehensive metadata instead of plain text.
- Each markdown file should include:
  - YAML frontmatter with metadata (title, original_url, filename, scraping_date, content_type, description, links_found, discovered_links, tags)
  - Structured content with title, source information, and clean text
  - Links section showing all discovered links with crawl status indicators
- Respect the original HTML file names and hierarchy of the original site when outputting files.
- The crawler should remove any previous files from the output/site-url folder before a new crawl for the site requested.

## Advanced Features

- **ALL Mode**: Support `--max-pages ALL` parameter to crawl all discoverable pages with a safety limit of 1000 pages maximum.
- **Link Discovery & Mapping**: Create a comprehensive sitemap.txt file in the root of each site's output folder containing:
  - Complete list of all unique links discovered during crawling
  - Links organized by source page showing where each link was found
  - Crawl status for each link (crawled vs discovered only)
  - Comprehensive crawl statistics and completion metrics
- **Progress Monitoring**: In ALL mode, provide progress updates every 10 pages showing crawl progress.

## Reporting & Documentation

- Generate a report.json file with comprehensive crawling results including:
  - The site URL requested
  - Max pages setting and ALL mode flag
  - Delay configuration
  - Robots.txt parameters detected (crawl_delay, request_rate, site_maps)
  - Time to run the crawling (duration in seconds)
  - Number of pages actually crawled
  - Total number of unique links discovered
  - Output folder created for the site
  - Detailed summary of errors found during the process with timestamps and error types
- The report should track different error types: driver_setup, timeout, webdriver, general, text_extraction, save_content, link_extraction, cleanup, sitemap_generation.

## Technical Requirements

- Create a Python virtual environment to install and import the required libraries.
- Dependencies should include: selenium, beautifulsoup4, lxml, requests.
- Implement comprehensive error handling for network timeouts, WebDriver issues, file system errors, and malformed HTML.
- The crawler should handle dynamic content loading using Selenium WebDriver with appropriate wait conditions.
- Support headless Chrome browser operation with proper user agent settings.

## Code Quality & Testing

- Write comprehensive unit tests covering all major functionality including:
  - Crawler initialization and configuration
  - Robots.txt parsing and compliance
  - Link extraction and discovery
  - Text content extraction with paragraph preservation
  - File path generation and hierarchy preservation
  - Markdown generation with metadata
  - Error handling scenarios
  - ALL mode parameter parsing and validation
- Include integration tests for end-to-end crawling scenarios.
- All tests should pass and maintain backward compatibility.

## User Experience

- Provide clear command-line help with parameter descriptions.
- Support case-insensitive "ALL" parameter (ALL, all, All should all work).
- Implement input validation with helpful error messages.
- Include a setup script for easy environment configuration.
- Create a demonstration script showing crawler capabilities.

## Documentation

- Create a comprehensive README.md with:
  - Feature overview and capabilities
  - Installation and setup instructions with virtual environment creation
  - Usage examples for different scenarios (basic crawling, ALL mode, configuration options)
  - Output structure documentation showing markdown format with metadata examples
  - Sitemap format explanation
  - Report format documentation with JSON schema examples
  - Troubleshooting guide and common issues
  - Performance considerations and best practices
  - Legal and ethical considerations for web crawling
- Include proper .gitignore file excluding output folders, virtual environments, and system files.

## Safety & Ethics

- Implement safety limits (1000 pages maximum even in ALL mode) to prevent runaway crawling.
- Respect robots.txt directives and provide compliance reporting.
- Include configurable delays between requests to be respectful of target servers.
- Provide warnings about legal and ethical considerations in documentation.
- Log and report all robots.txt violations or access denials.
