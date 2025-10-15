# Google Scholar MCP Server

A Model Context Protocol (MCP) server that provides tools for searching and retrieving academic publications and author information from Google Scholar. Built with [FastMCP](https://github.com/jlowin/fastmcp) and [scholarly](https://github.com/scholarly-python-package/scholarly).

## Features

This MCP server exposes the following tools for interacting with Google Scholar:

- **search_publications**: Search for academic publications by query
- **search_author**: Search for authors and get their complete profile
- **get_publication_details**: Get detailed information about a specific publication
- **get_author_by_id**: Retrieve author information by Google Scholar ID
- **search_by_keyword**: Find authors by research interests/keywords
- **download_pdf**: Download a PDF from a given URL (e.g., from eprint_url)
- **search_and_download_pdf**: Search for a paper and automatically download its PDF if available

## Installation

### Using uv (Recommended)

```bash
# Install dependencies
uv pip install -e .

# Or install directly
uv pip install fastmcp scholarly free-proxy
```

### Using pip

```bash
pip install fastmcp scholarly free-proxy
```

## Usage

### Running the Server

#### STDIO Transport (for local MCP clients like Claude Desktop)

```bash
python server.py
```

Or with uv:

```bash
uv run server.py
```

#### HTTP Transport (for web-based integrations)

```bash
python server.py --transport http --port 8000
```

### Configuring with Claude Desktop

Add this to your Claude Desktop MCP settings:

```json
{
  "mcpServers": {
    "google-scholar": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/path/to/google-scholar-mcp",
        "server.py"
      ]
    }
  }
}
```

Or if using Python directly:

```json
{
  "mcpServers": {
    "google-scholar": {
      "command": "python",
      "args": ["/path/to/google-scholar-mcp/server.py"]
    }
  }
}
```

## Available Tools

### 1. search_publications

Search for academic publications on Google Scholar.

**Parameters:**
- `query` (string): Search query (e.g., "machine learning transformers")
- `max_results` (int, optional): Maximum results to return (default: 10, max: 50)

**Example:**
```python
{
  "query": "deep learning for computer vision",
  "max_results": 5
}
```

**Returns:** List of publications with title, authors, venue, year, citations, abstract, and URLs.

### 2. search_author

Search for an author and get their complete profile.

**Parameters:**
- `author_name` (string): Name of the author to search for

**Example:**
```python
{
  "author_name": "Geoffrey Hinton"
}
```

**Returns:** Author profile including name, affiliation, citation metrics (h-index, i10-index), interests, and recent publications.

### 3. get_publication_details

Get detailed information about a specific publication.

**Parameters:**
- `title` (string): Title of the publication

**Example:**
```python
{
  "title": "Attention Is All You Need"
}
```

**Returns:** Detailed publication info including full abstract, BibTeX citation, and author IDs.

### 4. get_author_by_id

Retrieve author information by their Google Scholar ID.

**Parameters:**
- `scholar_id` (string): Google Scholar ID

**Example:**
```python
{
  "scholar_id": "JicYPdAAAAAJ"
}
```

**Returns:** Complete author profile with coauthors and publications.

### 5. search_by_keyword

Find authors by research interests or keywords.

**Parameters:**
- `keyword` (string): Research keyword (e.g., "quantum computing")
- `max_results` (int, optional): Maximum results (default: 10, max: 20)

**Example:**
```python
{
  "keyword": "natural language processing",
  "max_results": 10
}
```

**Returns:** List of authors with matching research interests.

### 6. download_pdf

Download a PDF file from a given URL.

**Parameters:**
- `pdf_url` (string): URL of the PDF to download
- `filename` (string, optional): Custom filename (without extension)

**Example:**
```python
{
  "pdf_url": "https://arxiv.org/pdf/1706.03762.pdf",
  "filename": "attention_is_all_you_need"
}
```

**Returns:** Download status, file path, filename, and file size information.

**Note:** PDFs are saved to the `pdfs/` directory in the project folder.

### 7. search_and_download_pdf

Search for a publication and automatically download its PDF if a free version is available.

**Parameters:**
- `query` (string): Search query or paper title
- `max_attempts` (int, optional): Number of search results to check (default: 5, max: 10)

**Example:**
```python
{
  "query": "Attention Is All You Need",
  "max_attempts": 5
}
```

**Returns:** Publication information and download status. If a free PDF is found, it will be downloaded automatically.

**Note:** This tool searches for papers with publicly available PDFs (via `eprint_url`). Not all papers have free PDFs available.

## PDF Downloads

The server can download freely available PDFs from sources like:
- arXiv preprints
- Open access repositories
- Author-uploaded versions
- Institutional repositories

**Important Notes:**
- Only freely available PDFs are downloaded (respecting copyright)
- PDFs are saved to the `pdfs/` directory
- Not all papers on Google Scholar have free PDFs available
- Some URLs may require additional access permissions

## Rate Limiting and Proxies

Google Scholar implements rate limiting. The server includes optional proxy support to help avoid rate limits:

1. **Free Proxies** (built-in): Uncomment `setup_proxy()` in `server.py` to enable automatic free proxy rotation.

2. **Custom Proxy**: You can configure your own proxy by modifying the `setup_proxy()` function in `server.py`.

**Note:** Free proxies may be unreliable. For production use, consider using a paid proxy service.

## Development

### Running Tests

```bash
uv run pytest
```

### Project Structure

```
google-scholar-mcp/
├── server.py           # Main MCP server implementation
├── pyproject.toml      # Project dependencies and metadata
├── README.md           # This file
├── cache/              # Cache directory (auto-generated)
└── pdfs/               # Downloaded PDFs (auto-generated)
```

## Limitations

- Google Scholar may rate limit requests. Use proxies for heavy usage.
- Some publication data may be incomplete depending on Scholar's availability.
- The scholarly library relies on web scraping, so it may break if Google Scholar changes its structure.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

WTFPL (Do What The Fuck You Want To Public License) - just do what the fuck you want to.

## Acknowledgments

- [FastMCP](https://github.com/jlowin/fastmcp) - Fast, Pythonic framework for building MCP servers
- [scholarly](https://github.com/scholarly-python-package/scholarly) - Python module to retrieve author and publication information from Google Scholar
- [Model Context Protocol](https://modelcontextprotocol.io/) - Open protocol for connecting AI assistants to data sources

## Troubleshooting

### "No module named 'fastmcp'" or similar errors

Make sure all dependencies are installed:
```bash
uv pip install -e .
```

### Rate limiting errors

If you encounter rate limiting:
1. Enable proxy support by uncommenting `setup_proxy()` in `server.py`
2. Add delays between requests
3. Consider using a paid proxy service

### Author/Publication not found

Not all authors or publications may be available on Google Scholar. Try variations of the search query or check the exact title/name on Google Scholar's website first.
