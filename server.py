"""Google Scholar MCP Server

A FastMCP server that provides tools for searching and retrieving academic publications
and author information from Google Scholar using the scholarly package.
"""

from fastmcp import FastMCP
from scholarly import scholarly, ProxyGenerator
from typing import Optional
import logging
import requests
import os
from pathlib import Path
import re

# Initialize the FastMCP server
mcp = FastMCP("Google Scholar MCP Server")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create pdfs directory for downloaded papers
PDF_DIR = Path("pdfs")
PDF_DIR.mkdir(exist_ok=True)

# Initialize proxy support (optional, helps avoid rate limiting)
def setup_proxy():
    """Setup free proxy to avoid rate limiting from Google Scholar."""
    try:
        pg = ProxyGenerator()
        pg.FreeProxies()
        scholarly.use_proxy(pg)
        logger.info("Proxy configured successfully")
        return True
    except Exception as e:
        logger.warning(f"Failed to setup proxy: {e}. Continuing without proxy.")
        return False


@mcp.tool
def search_publications(
    query: str,
    max_results: int = 10
) -> list[dict]:
    """Search for academic publications on Google Scholar.

    Args:
        query: Search query string (e.g., "machine learning transformers")
        max_results: Maximum number of results to return (default: 10, max: 50)

    Returns:
        List of publications with title, authors, venue, year, citations, and abstract
    """
    try:
        max_results = min(max_results, 50)  # Cap at 50 results
        search_query = scholarly.search_pubs(query)

        results = []
        for i, pub in enumerate(search_query):
            if i >= max_results:
                break

            result = {
                "title": pub.get("bib", {}).get("title", "N/A"),
                "authors": pub.get("bib", {}).get("author", []),
                "year": pub.get("bib", {}).get("pub_year", "N/A"),
                "venue": pub.get("bib", {}).get("venue", "N/A"),
                "abstract": pub.get("bib", {}).get("abstract", "N/A"),
                "num_citations": pub.get("num_citations", 0),
                "pub_url": pub.get("pub_url", ""),
                "eprint_url": pub.get("eprint_url", ""),
            }
            results.append(result)

        return results
    except Exception as e:
        logger.error(f"Error searching publications: {e}")
        return [{"error": str(e)}]


@mcp.tool
def search_author(
    author_name: str
) -> dict:
    """Search for an author on Google Scholar and get their profile.

    Args:
        author_name: Name of the author to search for

    Returns:
        Author profile with name, affiliation, citations, interests, and publications
    """
    try:
        search_query = scholarly.search_author(author_name)
        author = next(search_query)

        # Fill in complete author details
        author_filled = scholarly.fill(author)

        result = {
            "name": author_filled.get("name", "N/A"),
            "affiliation": author_filled.get("affiliation", "N/A"),
            "email_domain": author_filled.get("email_domain", "N/A"),
            "interests": author_filled.get("interests", []),
            "citedby": author_filled.get("citedby", 0),
            "citedby5y": author_filled.get("citedby5y", 0),
            "hindex": author_filled.get("hindex", 0),
            "hindex5y": author_filled.get("hindex5y", 0),
            "i10index": author_filled.get("i10index", 0),
            "i10index5y": author_filled.get("i10index5y", 0),
            "scholar_id": author_filled.get("scholar_id", ""),
            "homepage": author_filled.get("homepage", ""),
            "publications": [
                {
                    "title": pub.get("bib", {}).get("title", "N/A"),
                    "year": pub.get("bib", {}).get("pub_year", "N/A"),
                    "citation_count": pub.get("num_citations", 0)
                }
                for pub in author_filled.get("publications", [])[:20]  # Limit to first 20
            ]
        }

        return result
    except StopIteration:
        return {"error": f"Author '{author_name}' not found"}
    except Exception as e:
        logger.error(f"Error searching author: {e}")
        return {"error": str(e)}


@mcp.tool
def get_publication_details(
    title: str
) -> dict:
    """Get detailed information about a specific publication.

    Args:
        title: Title of the publication to search for

    Returns:
        Detailed publication information including full abstract, citations, and BibTeX
    """
    try:
        search_query = scholarly.search_pubs(title)
        pub = next(search_query)

        # Fill in complete publication details
        pub_filled = scholarly.fill(pub)

        result = {
            "title": pub_filled.get("bib", {}).get("title", "N/A"),
            "authors": pub_filled.get("bib", {}).get("author", []),
            "year": pub_filled.get("bib", {}).get("pub_year", "N/A"),
            "venue": pub_filled.get("bib", {}).get("venue", "N/A"),
            "publisher": pub_filled.get("bib", {}).get("publisher", "N/A"),
            "abstract": pub_filled.get("bib", {}).get("abstract", "N/A"),
            "num_citations": pub_filled.get("num_citations", 0),
            "pub_url": pub_filled.get("pub_url", ""),
            "eprint_url": pub_filled.get("eprint_url", ""),
            "author_ids": pub_filled.get("author_id", []),
            "bibtex": scholarly.bibtex(pub_filled) if pub_filled else "N/A"
        }

        return result
    except StopIteration:
        return {"error": f"Publication with title '{title}' not found"}
    except Exception as e:
        logger.error(f"Error getting publication details: {e}")
        return {"error": str(e)}


@mcp.tool
def get_author_by_id(
    scholar_id: str
) -> dict:
    """Get author information by their Google Scholar ID.

    Args:
        scholar_id: Google Scholar ID of the author

    Returns:
        Complete author profile information
    """
    try:
        author = scholarly.search_author_id(scholar_id)
        author_filled = scholarly.fill(author)

        result = {
            "name": author_filled.get("name", "N/A"),
            "affiliation": author_filled.get("affiliation", "N/A"),
            "email_domain": author_filled.get("email_domain", "N/A"),
            "interests": author_filled.get("interests", []),
            "citedby": author_filled.get("citedby", 0),
            "citedby5y": author_filled.get("citedby5y", 0),
            "hindex": author_filled.get("hindex", 0),
            "hindex5y": author_filled.get("hindex5y", 0),
            "i10index": author_filled.get("i10index", 0),
            "i10index5y": author_filled.get("i10index5y", 0),
            "scholar_id": author_filled.get("scholar_id", ""),
            "homepage": author_filled.get("homepage", ""),
            "coauthors": [
                {
                    "name": coauthor.get("name", "N/A"),
                    "scholar_id": coauthor.get("scholar_id", ""),
                    "affiliation": coauthor.get("affiliation", "N/A")
                }
                for coauthor in author_filled.get("coauthors", [])
            ],
            "publications": [
                {
                    "title": pub.get("bib", {}).get("title", "N/A"),
                    "year": pub.get("bib", {}).get("pub_year", "N/A"),
                    "citation_count": pub.get("num_citations", 0)
                }
                for pub in author_filled.get("publications", [])[:20]
            ]
        }

        return result
    except Exception as e:
        logger.error(f"Error getting author by ID: {e}")
        return {"error": str(e)}


@mcp.tool
def search_by_keyword(
    keyword: str,
    max_results: int = 10
) -> list[dict]:
    """Search for authors by research keyword/interest.

    Args:
        keyword: Research keyword (e.g., "machine learning", "quantum computing")
        max_results: Maximum number of author results (default: 10, max: 20)

    Returns:
        List of authors with matching research interests
    """
    try:
        max_results = min(max_results, 20)
        search_query = scholarly.search_keyword(keyword)

        results = []
        for i, author in enumerate(search_query):
            if i >= max_results:
                break

            result = {
                "name": author.get("name", "N/A"),
                "affiliation": author.get("affiliation", "N/A"),
                "email_domain": author.get("email_domain", "N/A"),
                "interests": author.get("interests", []),
                "citedby": author.get("citedby", 0),
                "scholar_id": author.get("scholar_id", "")
            }
            results.append(result)

        return results
    except Exception as e:
        logger.error(f"Error searching by keyword: {e}")
        return [{"error": str(e)}]


@mcp.tool
def download_pdf(
    pdf_url: str,
    filename: Optional[str] = None
) -> dict:
    """Download a PDF from a given URL (e.g., from eprint_url).

    Args:
        pdf_url: URL of the PDF to download
        filename: Optional custom filename (without extension). If not provided, generates from URL

    Returns:
        Dictionary with download status, file path, and file size
    """
    try:
        if not pdf_url:
            return {"error": "No PDF URL provided"}

        # Generate filename from URL or use provided name
        if not filename:
            # Extract filename from URL or generate from title
            filename = re.sub(r'[^\w\-_]', '_', pdf_url.split('/')[-1])
            if not filename.endswith('.pdf'):
                filename = filename[:100] + '.pdf'  # Limit length
        else:
            # Sanitize filename
            filename = re.sub(r'[^\w\-_\. ]', '_', filename)
            if not filename.endswith('.pdf'):
                filename += '.pdf'

        filepath = PDF_DIR / filename

        # Download the PDF
        logger.info(f"Downloading PDF from {pdf_url}")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(pdf_url, headers=headers, timeout=30, stream=True)
        response.raise_for_status()

        # Check if it's actually a PDF
        content_type = response.headers.get('Content-Type', '')
        if 'pdf' not in content_type.lower() and not pdf_url.endswith('.pdf'):
            logger.warning(f"URL may not be a PDF. Content-Type: {content_type}")

        # Save the file
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        file_size = filepath.stat().st_size
        file_size_mb = file_size / (1024 * 1024)

        logger.info(f"PDF downloaded successfully: {filepath} ({file_size_mb:.2f} MB)")

        return {
            "status": "success",
            "filepath": str(filepath.absolute()),
            "filename": filename,
            "size_bytes": file_size,
            "size_mb": round(file_size_mb, 2),
            "url": pdf_url
        }

    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error downloading PDF: {e}")
        return {"error": f"HTTP error: {e.response.status_code} - {e.response.reason}"}
    except requests.exceptions.Timeout:
        logger.error("Timeout downloading PDF")
        return {"error": "Download timeout after 30 seconds"}
    except requests.exceptions.RequestException as e:
        logger.error(f"Error downloading PDF: {e}")
        return {"error": f"Download error: {str(e)}"}
    except Exception as e:
        logger.error(f"Unexpected error downloading PDF: {e}")
        return {"error": str(e)}


@mcp.tool
def search_and_download_pdf(
    query: str,
    max_attempts: int = 5
) -> dict:
    """Search for a publication and attempt to download its PDF if available.

    Args:
        query: Search query or paper title
        max_attempts: Number of search results to check for PDFs (default: 5, max: 10)

    Returns:
        Dictionary with publication info and download status
    """
    try:
        max_attempts = min(max_attempts, 10)
        search_query = scholarly.search_pubs(query)

        for i, pub in enumerate(search_query):
            if i >= max_attempts:
                break

            title = pub.get("bib", {}).get("title", "N/A")
            eprint_url = pub.get("eprint_url", "")
            pub_url = pub.get("pub_url", "")

            logger.info(f"Checking paper {i+1}: {title}")

            # Try eprint_url first (usually direct PDF links)
            if eprint_url:
                logger.info(f"Found eprint_url: {eprint_url}")

                # Generate filename from title
                safe_title = re.sub(r'[^\w\-_\. ]', '_', title)[:100]

                download_result = download_pdf(eprint_url, safe_title)

                if download_result.get("status") == "success":
                    return {
                        "status": "success",
                        "title": title,
                        "authors": pub.get("bib", {}).get("author", []),
                        "year": pub.get("bib", {}).get("pub_year", "N/A"),
                        "venue": pub.get("bib", {}).get("venue", "N/A"),
                        "pdf_url": eprint_url,
                        "download": download_result
                    }

        return {
            "status": "not_found",
            "message": f"No freely available PDF found in first {max_attempts} results for query: {query}",
            "suggestion": "Try using the exact paper title or check pub_url/eprint_url from search_publications"
        }

    except Exception as e:
        logger.error(f"Error in search_and_download_pdf: {e}")
        return {"error": str(e)}


# Optional: Setup proxy on startup
# Uncomment the line below if you want to use proxy by default
# setup_proxy()

if __name__ == "__main__":
    mcp.run()
