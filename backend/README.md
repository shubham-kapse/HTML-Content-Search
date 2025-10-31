# HTML Search Backend API

A FastAPI backend that fetches HTML content, processes it into chunks, and provides semantic search capabilities using Pinecone vector database.

## Features

- **HTML Fetching**: Fetches HTML content from any URL
- **HTML Parsing**: Extracts clean text content using BeautifulSoup
- **Tokenization**: Splits content into chunks of maximum 500 tokens each
- **Vector Storage**: Indexes chunks in Pinecone for semantic search
- **Semantic Search**: Returns top 10 most relevant chunks for any query

## Setup

### 1. Activate Virtual Environment

**Windows PowerShell:**
```powershell
cd backend
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**
```cmd
cd backend
venv\Scripts\activate.bat
```

**Or use the provided scripts:**
```powershell
.\start_server.ps1
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Variables

The `.env` file should contain your Pinecone API key:

```env
PINECONE_API_KEY=your_api_key_here
```

**Note**: The `.env` file is already in `.gitignore` for security.

### 4. Run the Server

Make sure you've activated the virtual environment first, then:

```bash
python main.py
```

Or using uvicorn:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

**Important**: Always activate the virtual environment before running the server or installing packages!

## API Endpoints

### Health Check
- `GET /` - Basic status
- `GET /health` - Detailed health check

### Process URL
- `POST /process-url` - Fetch HTML from URL, process it, and index chunks
  ```json
  {
    "url": "https://example.com"
  }
  ```

### Search
- `POST /search` - Search for query across indexed chunks
  ```json
  {
    "query": "your search query",
    "index_name": "html-chunks"  // optional
  }
  ```

### Index Management
- `GET /indexes/{index_name}/stats` - Get index statistics
- `DELETE /indexes/{index_name}` - Delete an index

## API Documentation

Once the server is running:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Usage Example

1. **Process a URL**:
   ```bash
   curl -X POST "http://localhost:8000/process-url" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com"}'
   ```

2. **Search for content**:
   ```bash
   curl -X POST "http://localhost:8000/search" \
     -H "Content-Type: application/json" \
     -d '{"query": "what is machine learning"}'
   ```

## Architecture

- **main.py**: FastAPI application with endpoints
- **html_processor.py**: HTML fetching, parsing, and chunking
- **vector_store.py**: Pinecone integration and embeddings
- **search_service.py**: Search orchestration

## Technology Stack

- **FastAPI**: Web framework
- **BeautifulSoup**: HTML parsing
- **Transformers**: Tokenization
- **Sentence Transformers**: Text embeddings (all-MiniLM-L6-v2)
- **Pinecone**: Vector database
- **aiohttp**: Async HTTP client

## Notes

- Chunks are limited to 500 tokens maximum
- Uses semantic search for better relevance matching
- Embeddings use the `all-MiniLM-L6-v2` model (384 dimensions)
- First run will download the tokenizer and embedding models (may take a few minutes)

