# Google Scholar MCP Server - Usage Examples

## Basic Search Examples

### Search for Publications

```json
{
  "tool": "search_publications",
  "arguments": {
    "query": "attention mechanisms in neural networks",
    "max_results": 5
  }
}
```

### Search for an Author

```json
{
  "tool": "search_author",
  "arguments": {
    "author_name": "Yann LeCun"
  }
}
```

### Get Publication Details

```json
{
  "tool": "get_publication_details",
  "arguments": {
    "title": "ImageNet Classification with Deep Convolutional Neural Networks"
  }
}
```

## PDF Download Examples

### Example 1: Search and Auto-Download

Search for a paper and automatically download it if a free PDF is available:

```json
{
  "tool": "search_and_download_pdf",
  "arguments": {
    "query": "Attention Is All You Need",
    "max_attempts": 3
  }
}
```

**Response:**
```json
{
  "status": "success",
  "title": "Attention Is All You Need",
  "authors": ["Ashish Vaswani", "Noam Shazeer", "..."],
  "year": "2017",
  "venue": "Advances in neural information processing systems",
  "pdf_url": "https://arxiv.org/pdf/1706.03762",
  "download": {
    "status": "success",
    "filepath": "/home/user/google-scholar-mcp/pdfs/Attention_Is_All_You_Need.pdf",
    "filename": "Attention_Is_All_You_Need.pdf",
    "size_mb": 2.1
  }
}
```

### Example 2: Download from Known URL

If you already have a PDF URL (from `search_publications` or elsewhere):

```json
{
  "tool": "download_pdf",
  "arguments": {
    "pdf_url": "https://arxiv.org/pdf/1706.03762.pdf",
    "filename": "transformer_paper"
  }
}
```

**Response:**
```json
{
  "status": "success",
  "filepath": "/home/user/google-scholar-mcp/pdfs/transformer_paper.pdf",
  "filename": "transformer_paper.pdf",
  "size_bytes": 2201498,
  "size_mb": 2.1,
  "url": "https://arxiv.org/pdf/1706.03762.pdf"
}
```

### Example 3: Two-Step Process

First, search for papers to see what's available:

```json
{
  "tool": "search_publications",
  "arguments": {
    "query": "BERT language model",
    "max_results": 3
  }
}
```

**Response includes `eprint_url` for papers with PDFs:**
```json
[
  {
    "title": "BERT: Pre-training of Deep Bidirectional Transformers...",
    "authors": ["Jacob Devlin", "..."],
    "year": "2018",
    "eprint_url": "https://arxiv.org/pdf/1810.04805",
    "pub_url": "https://arxiv.org/abs/1810.04805",
    ...
  }
]
```

Then download the PDF using the `eprint_url`:

```json
{
  "tool": "download_pdf",
  "arguments": {
    "pdf_url": "https://arxiv.org/pdf/1810.04805",
    "filename": "BERT_paper"
  }
}
```

## Advanced Workflows

### Workflow 1: Research Paper Collection

1. Search by keyword to find researchers in a field
2. Get their profiles to see their publications
3. Download PDFs of their most cited papers

```json
// Step 1: Find researchers
{
  "tool": "search_by_keyword",
  "arguments": {
    "keyword": "graph neural networks",
    "max_results": 5
  }
}

// Step 2: Get author details (using scholar_id from step 1)
{
  "tool": "get_author_by_id",
  "arguments": {
    "scholar_id": "ABC123XYZ"
  }
}

// Step 3: Download papers from the author's publication list
// (repeat for each paper with an eprint_url)
{
  "tool": "search_and_download_pdf",
  "arguments": {
    "query": "Semi-Supervised Classification with Graph Convolutional Networks"
  }
}
```

### Workflow 2: Literature Review

1. Search for papers on a specific topic
2. Get detailed information including citations
3. Download available PDFs
4. Get BibTeX for citation management

```json
// Step 1: Search publications
{
  "tool": "search_publications",
  "arguments": {
    "query": "reinforcement learning for robotics",
    "max_results": 10
  }
}

// Step 2: Get details and BibTeX for interesting papers
{
  "tool": "get_publication_details",
  "arguments": {
    "title": "Deep Reinforcement Learning for Robotic Manipulation"
  }
}

// Step 3: Download the PDF
{
  "tool": "search_and_download_pdf",
  "arguments": {
    "query": "Deep Reinforcement Learning for Robotic Manipulation"
  }
}
```

## Tips for PDF Downloads

### Best Success Rate

- Use exact paper titles from Google Scholar
- Papers from arXiv have the highest availability
- Open access journals provide direct PDF links
- Recent papers (< 5 years) often have preprints

### Common PDF Sources

1. **arXiv** - Almost always available
   - Format: `https://arxiv.org/pdf/XXXX.XXXXX.pdf`

2. **PubMed Central** - Open access biomedical papers
   - Usually available for life sciences research

3. **Institutional Repositories** - University-hosted papers
   - Varies by institution

4. **Author's Personal Pages** - Sometimes linked
   - Hit or miss availability

### What to Do When PDF Not Found

If `search_and_download_pdf` doesn't find a PDF:

1. Check the `pub_url` - might be paywalled but could have info
2. Search the paper on arXiv directly
3. Check the author's personal website or Google Scholar profile
4. Use the paper's DOI to check if it's open access
5. Check your institution's library access

### File Organization

Downloaded PDFs are saved to `pdfs/` with sanitized filenames:
- Spaces and special characters replaced with underscores
- Truncated to 100 characters if too long
- `.pdf` extension always added

Example filenames:
- `Attention_Is_All_You_Need.pdf`
- `BERT__Pre_training_of_Deep_Bidirectional_Transformers.pdf`
- `Deep_Learning_for_Computer_Vision.pdf`

## Error Handling

### Common Errors and Solutions

**Error: "No freely available PDF found"**
- The paper is paywalled or not available
- Try searching for a preprint version on arXiv
- Check the author's personal website

**Error: "HTTP error: 404"**
- URL is broken or paper was removed
- Try searching for the paper again to get updated URL

**Error: "Download timeout"**
- Large file or slow connection
- The tool retries automatically; if it fails, try again later

**Error: "Rate limiting"**
- Too many requests to Google Scholar
- Enable proxy support in `server.py`
- Wait a few minutes before retrying
