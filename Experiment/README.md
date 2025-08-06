# 1A_Experiment - GPT Researcher Scraping Experiments

This directory contains experimental code, tests, and comparison results for different web scraping approaches used in the GPT Researcher project. The primary focus is on comparing and evaluating Firecrawl scraping against traditional HTML downloading methods for improved content extraction and research capabilities.

## Overview

The experiments in this folder test various scraping methods to optimize how GPT Researcher gathers and processes web content. The main comparison is between:

1. **Firecrawl Downloader** - A specialized scraping tool integrated with GPT Researcher
2. **Standard HTML Downloader** - Traditional HTML-based web scraping methods

## Directory Structure

- **`DPO_Firecrawl_vs_HTML_Scraping_Result/`** - Contains comparison results between Firecrawl and HTML downloaders
- **`Firecrawl_scraped_content_context_result/`** - Stores raw results from Firecrawl scraping tests
- **`GPTR_Firecrawl_Scraper_Result/`** - Experimental results from GPTR Firecrawl scraper tests
- **`Tone_Exploration_Result/`** - Tone analysis experiments on scraped content
- **`Depth_Breadth_Exploration_Result/`** - Markdown report results generated from scraped content
- **`downloader_firecrawldownloader/`** - Firecrawl downloader  outputs
- **`downloader_htmldownloader/`** - HTML downloader outputs
- **`document_attachment/`** - Test documents used for attachment processing experiments

## Scripts

The key scripts in this directory include:

- **`GPTR_Firecrawl_test.py`** - Test script for the GPTR FireCrawl scraping module with detailed debugging
- **`DPO_Firecrawl_Downloader.py`** - Code to run DPO FireCrawl downloader 
- **`DPO_HTML_Downloader.py`** - Code to run DPO HTML downloader 
- **`depth_breadth_exploration_test.py`** - Code to run GPT Researcher Deep Research with Resource Monitoring which is used to experiment with the deep and breadth

## Usage

To run the Firecrawl that is not from DPO for scraping test:

```bash
python GPTR_Firecrawl_test.py
```

To compare Firecrawl and HTML downloaders from DPO:

```bash
python DPO_Firecrawl_Downloader.py
python DPO_HTML_Downloader.py
```

## Environment Setup

These experiments require environment variables to be set, particularly:
- GL SDK for DPO HTML Scrapper and Firecrawl Scrapper 
- `FIRECRAWL_API_KEY` - API key for the Firecrawl service

The scripts use dotenv for loading environment variables, so you can create a `.env` file in the project root with your API keys.

## Experiment Results

The experiment results demonstrate the differences between Firecrawl and traditional HTML downloaders in several dimensions:

1. Content extraction quality
2. Handling of dynamic content
3. Structure preservation
4. Metadata extraction
5. Processing efficiency

Detailed comparison results can be found in the corresponding result directories.

## Integration with GPT Researcher

These experiments contribute to improving the scraping capabilities of the [GPT Researcher](https://github.com/assafelovic/gpt-researcher) project by identifying the most effective methods for web content extraction and processing.

## Notes
- Some experiments may require specific API keys or credentials to run successfully
- The experimental results in this directory are meant for research and development purposes