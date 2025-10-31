# 🔍 HTML Content Search Application

A modern full-stack web application for processing website HTML content and performing intelligent semantic search using AI-powered vector embeddings. Built with FastAPI and Next.js, leveraging Pinecone as the vector database for lightning-fast semantic search capabilities.

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=next.js&logoColor=white)
![Pinecone](https://img.shields.io/badge/Pinecone-430098?style=for-the-badge&logo=pinecone&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)

## ✨ Features

- 🌐 **HTML Content Processing**: Automatically fetch, parse, and chunk HTML content from any URL
- 🤖 **AI-Powered Search**: Semantic search using Sentence Transformers and vector embeddings
- 🚀 **Fast & Scalable**: Built on Pinecone's serverless vector database for instant search results
- 💅 **Modern UI**: Beautiful, responsive interface with animations and dark mode support
- 🔒 **Robust Error Handling**: Comprehensive error handling with user-friendly notifications
- 📊 **Relevance Scoring**: Intelligent relevance scoring to filter and rank search results
- ⚡ **Real-time Updates**: Live processing status and instant search results
- 🎯 **Tokenization**: Smart text chunking with configurable token limits (max 500 tokens per chunk)

## 📋 Table of Contents

- [Prerequisites](#-prerequisites)
- [Quick Start](#-quick-start)
- [Detailed Setup](#-detailed-setup)
- [Project Structure](#-project-structure)
- [Usage Guide](#-usage-guide)
- [API Documentation](#-api-documentation)
- [Configuration](#-configuration)
- [Architecture](#-architecture)
- [Testing](#-testing)
- [Troubleshooting](#-troubleshooting)
- [Technologies Used](#-technologies-used)
- [Contributing](#-contributing)

## 🚀 Prerequisites

Before you begin, ensure you have the following installed:

### Required Software

| Software | Version | Download Link |
|----------|---------|---------------|
| **Python** | 3.8+ (3.13 recommended) | [python.org](https://www.python.org/downloads/) |
| **Node.js** | 18+ | [nodejs.org](https://nodejs.org/) |
| **npm** | Comes with Node.js | - |
| **Pinecone Account** | Free tier available | [pinecone.io](https://www.pinecone.io/) |
| **Git** | Optional | [git-scm.com](https://git-scm.com/) |

### System Requirements

- **OS**: Windows 10+, macOS 10.15+, or Linux
- **RAM**: Minimum 4GB (8GB recommended for ML models)
- **Disk Space**: ~2GB for dependencies and models
- **Internet**: Required for initial setup and API calls

## ⚡ Quick Start

Get the application running in 5 minutes:

### 1. Clone the Repository

```bash
git clone <repository-url>
cd "New folder"
```

### 2. Backend Setup (Terminal 1)

```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# OR
source venv/bin/activate      # macOS/Linux

pip install -r requirements.txt
```

**Configure Pinecone API Key:**
Edit `backend/.env`:
```env
PINECONE_API_KEY=your_pinecone_api_key_here
```

**Start Backend:**
```bash
python main.py
```
✅ Backend running on `http://localhost:8000`

### 3. Frontend Setup (Terminal 2)

```bash
cd frontend
npm install
npm run dev
```
✅ Frontend running on `http://localhost:3000`

### 4. Open in Browser

Navigate to: **http://localhost:3000** 🎉

## 📖 Detailed Setup

### Backend Setup

#### Step 1: Create Virtual Environment

**Windows PowerShell:**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**
```cmd
cd backend
python -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

#### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

⚠️ **Note**: First-time installation downloads ML models (~500MB). This may take 5-10 minutes depending on your internet speed.

#### Step 3: Configure Environment Variables

Edit `backend/.env`:

```env
# Pinecone Configuration (REQUIRED)
PINECONE_API_KEY=your_pinecone_api_key_here

# Optional: Customize these defaults
PINECONE_INDEX_NAME=html-chunks
PINECONE_DIMENSION=384
PINECONE_CLOUD=aws
PINECONE_REGION=us-east-1

# API Settings
API_HOST=0.0.0.0
API_PORT=8000

# Processing Settings
MAX_TOKENS_PER_CHUNK=500
TOKENIZER_MODEL=gpt2
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Search Settings
DEFAULT_TOP_K=10
DEFAULT_MIN_SCORE=0.2
```

**Getting a Pinecone API Key:**
1. Go to [pinecone.io](https://www.pinecone.io/)
2. Sign up for a free account
3. Create a new project
4. Copy your API key from the dashboard
5. Paste it in `backend/.env`

#### Step 4: Start the Server

**Option A - Using Python:**
```bash
python main.py
```

**Option B - Using Uvicorn:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Option C - Using PowerShell Script (Windows):**
```powershell
.\start_server.ps1
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Frontend Setup

#### Step 1: Install Dependencies

```bash
cd frontend
npm install
```

#### Step 2: Configure API URL (Optional)

Create `frontend/.env.local` if you need to change the API URL:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

#### Step 3: Start Development Server

```bash
npm run dev
```

You should see:
```
▲ Next.js 16.0.1
- Local:        http://localhost:3000
```

## 📁 Project Structure

```
.
├── backend/                          # FastAPI Backend
│   ├── main.py                      # Main FastAPI application & API endpoints
│   ├── html_processor.py            # HTML fetching, parsing, and chunking logic
│   ├── vector_store.py              # Pinecone integration & embedding generation
│   ├── search_service.py            # Search orchestration service
│   ├── config.py                    # Centralized configuration management
│   ├── logger_config.py             # Structured logging configuration
│   ├── exceptions.py                # Custom exception classes
│   ├── requirements.txt              # Python dependencies
│   ├── .env                         # Environment variables (included)
│   ├── .gitignore                   # Git ignore rules
│   ├── start_server.ps1             # PowerShell startup script
│   └── start_server.bat             # Batch startup script
│
├── frontend/                         # Next.js Frontend
│   ├── app/
│   │   ├── page.tsx                 # Main search interface component
│   │   ├── layout.tsx               # Root layout with metadata
│   │   ├── globals.css              # Global styles with animations
│   │   └── components/
│   │       ├── UrlForm.tsx          # URL processing form component
│   │       ├── SearchForm.tsx       # Search query form component
│   │       ├── ResultsList.tsx      # Search results display component
│   │       └── ToastProvider.tsx    # Toast notification provider
│   ├── lib/
│   │   └── api.ts                   # API client utilities
│   ├── package.json                 # Node.js dependencies
│   ├── tsconfig.json                # TypeScript configuration
│   └── next.config.ts               # Next.js configuration
│
├── README.md                         # This file
├── TEST_URLS.md                     # Test URL suggestions
├── WALKTHROUGH_GUIDE.md             # Video walkthrough script
├── SLIDE_DECK_OUTLINE.md            # Presentation outline
├── REQUIREMENTS_CHECKLIST.md        # Requirements verification
└── IMPROVEMENTS.md                  # Code quality improvements
```

## 🎯 Usage Guide

### Basic Workflow

1. **Process a Website URL:**
   - Enter a URL in the "Step 1: Process Website URL" section
   - Click "Process URL"
   - Wait for the success notification (typically 10-30 seconds)

2. **Search the Content:**
   - Enter your search query in the "Step 2: Search Content" section
   - Click "Search"
   - View the top results with relevance scores

### Example Usage

**Example 1: FastAPI Documentation**

```
Step 1: Process URL
URL: https://fastapi.tiangolo.com/
→ Click "Process URL"
→ Wait for: "Successfully processed 45 chunks"

Step 2: Search
Query: "routing"
→ Click "Search"
→ View 10 results with relevance scores (e.g., 78.5%, 72.3%, ...)
```

**Example 2: Wikipedia Article**

```
Step 1: Process URL
URL: https://en.wikipedia.org/wiki/Artificial_intelligence

Step 2: Search
Query: "machine learning"
→ View relevant AI/ML content chunks
```

### Understanding Results

- **Relevance Score**: Percentage indicating how relevant the chunk is to your query (higher is better)
- **Token Count**: Number of tokens in the chunk (max 500 per chunk)
- **Content**: The actual text chunk from the processed webpage
- **Source URL**: Link back to the original webpage

## 🔌 API Documentation

### Base URL

```
http://localhost:8000
```

### Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Endpoints

| Method | Endpoint | Description | Request Body |
|--------|----------|-------------|--------------|
| `GET` | `/` | Basic health check | - |
| `GET` | `/health` | Detailed health status with Pinecone connection | - |
| `POST` | `/process-url` | Process and index HTML from URL | `{"url": "https://example.com"}` |
| `POST` | `/search` | Search indexed content | `{"query": "search term", "top_k": 10, "min_score": 0.2}` |
| `GET` | `/indexes/{name}/stats` | Get index statistics | - |
| `DELETE` | `/indexes/{name}` | Delete an index | - |

### Example API Calls

**Process URL:**
```bash
curl -X POST "http://localhost:8000/process-url" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

**Response:**
```json
{
  "url": "https://example.com",
  "chunks_created": 5,
  "message": "Successfully processed and indexed HTML content"
}
```

**Search:**
```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "example", "top_k": 10, "min_score": 0.2}'
```

**Response:**
```json
{
  "query": "example",
  "results": [
    {
      "chunk_id": "chunk_0",
      "content": "This is an example...",
      "relevance_score": 0.85,
      "token_count": 245,
      "metadata": {
        "source_url": "https://example.com"
      }
    }
  ],
  "total_results": 1
}
```

## ⚙️ Configuration

### Backend Configuration

Edit `backend/.env` for advanced settings:

```env
# API Settings
API_HOST=0.0.0.0
API_PORT=8000
ENVIRONMENT=development
LOG_LEVEL=INFO

# CORS Settings
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Pinecone Settings
PINECONE_API_KEY=your_key_here
PINECONE_INDEX_NAME=html-chunks
PINECONE_DIMENSION=384
PINECONE_CLOUD=aws
PINECONE_REGION=us-east-1

# Processing Settings
MAX_TOKENS_PER_CHUNK=500
TOKENIZER_MODEL=gpt2
EMBEDDING_MODEL=all-MiniLM-L6-v2
HTTP_TIMEOUT=30
HTTP_MAX_SIZE=10485760

# Search Settings
DEFAULT_TOP_K=10
DEFAULT_MIN_SCORE=0.2
BATCH_SIZE=100
```

### Frontend Configuration

Create `frontend/.env.local` to customize:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🏗️ Architecture

### System Overview

```
┌─────────────────┐
│   User Browser  │
│  (Next.js App)  │
└────────┬────────┘
         │ HTTP/REST
         │
┌────────▼────────┐
│  FastAPI Server │
│   (Backend)     │
└────────┬────────┘
         │
    ┌────┴────┬────────────────┬──────────────┐
    │         │                │              │
┌───▼───┐ ┌──▼──┐         ┌────▼────┐   ┌─────▼─────┐
│ HTML  │ │Search│         │ Vector  │   │ Sentence │
│Processor│ │Service│         │ Store    │   │Transformers│
└───────┘ └─────┘         └────┬────┘   └────────────┘
                               │
                         ┌─────▼─────┐
                         │  Pinecone  │
                         │   Vector   │
                         │  Database  │
                         └────────────┘
```

### Data Flow

1. **URL Processing:**
   - User submits URL → `html_processor.py` fetches HTML
   - HTML parsed and cleaned using BeautifulSoup
   - Content tokenized and split into chunks (max 500 tokens)
   - Chunks embedded using Sentence Transformers
   - Embeddings stored in Pinecone vector database

2. **Search:**
   - User submits search query
   - Query embedded using same Sentence Transformers model
   - Vector similarity search performed in Pinecone
   - Results filtered by relevance score threshold
   - Top K results returned to frontend

### Key Components

- **HTML Processor**: Handles fetching, parsing, cleaning, and chunking
- **Vector Store**: Manages Pinecone integration and embedding operations
- **Search Service**: Orchestrates the search workflow
- **Configuration**: Centralized settings management
- **Logging**: Structured JSON logging for debugging

## 🧪 Testing

### Recommended Test URLs

See `TEST_URLS.md` for comprehensive list. Quick examples:

1. **FastAPI Docs**: `https://fastapi.tiangolo.com/`
   - Try queries: "routing", "async", "dependencies"

2. **React Docs**: `https://react.dev/`
   - Try queries: "hooks", "components", "state"

3. **Wikipedia**: `https://en.wikipedia.org/wiki/Artificial_intelligence`
   - Try queries: "machine learning", "neural networks"

### Expected Behavior

- **Processing**: 10-30 seconds for typical pages, creates 5-50 chunks
- **Search**: < 2 seconds response time, returns top 10 results
- **Relevance**: Scores above 20% shown (configurable)
- **UI**: Smooth animations, real-time notifications, responsive design

## 🐛 Troubleshooting

### Backend Issues

**Problem**: `ModuleNotFoundError: No module named 'fastapi'`
- **Solution**: Ensure virtual environment is activated
  ```bash
  .\venv\Scripts\Activate.ps1  # Windows
  source venv/bin/activate      # macOS/Linux
  ```

**Problem**: `PINECONE_API_KEY not found`
- **Solution**: Check `backend/.env` exists and contains valid API key
  ```env
  PINECONE_API_KEY=your_key_here
  ```

**Problem**: `Port 8000 already in use`
- **Solution**: Change port in `backend/.env`:
  ```env
  API_PORT=8001
  ```

**Problem**: Slow first-time model download
- **Solution**: Normal behavior. Models (~500MB) download on first run. Wait 5-10 minutes.

**Problem**: `Error fetching URL: HTTP 403`
- **Solution**: Some websites block automated requests. Try a different URL or check if the site requires authentication.

**Problem**: `Unexpected error fetching URL: ClientSession._request() got an unexpected keyword argument 'max_size'`
- **Solution**: This was fixed. Ensure you're using the latest code. Restart the server if needed.

### Frontend Issues

**Problem**: `Cannot connect to server`
- **Solution**: 
  1. Ensure backend is running on `http://localhost:8000`
  2. Check `frontend/lib/api.ts` has correct `API_BASE_URL`
  3. Verify no firewall is blocking the connection

**Problem**: `npm install` fails
- **Solution**: Clear cache and retry:
  ```bash
  npm cache clean --force
  rm -rf node_modules package-lock.json
  npm install
  ```

**Problem**: CORS errors
- **Solution**: Backend CORS is configured. If issues persist:
  1. Check `backend/config.py` CORS settings
  2. Ensure frontend URL is in `CORS_ORIGINS`

**Problem**: Build errors with TypeScript
- **Solution**: 
  ```bash
  npm install typescript@^5
  npm install @types/node @types/react @types/react-dom
  ```

### Pinecone Issues

**Problem**: `Failed to create index`
- **Solution**: 
  1. Verify API key is valid in Pinecone dashboard
  2. Check you have available quota (free tier: 1 project)
  3. Ensure index name doesn't already exist

**Problem**: Index creation timeout
- **Solution**: Wait 1-2 minutes. Pinecone serverless index creation is asynchronous.

**Problem**: No search results
- **Solution**: 
  1. Verify URL was processed successfully
  2. Lower `min_score` threshold in search request (default 0.2)
  3. Try different search queries
  4. Check backend logs for score ranges

**Problem**: `ValueError: PINECONE_API_KEY not found in environment variables`
- **Solution**: Ensure `.env` file is in `backend/` directory and contains valid API key

## 🛠️ Technologies Used

### Backend Stack

| Technology | Version | Purpose |
|-----------|---------|---------|
| **FastAPI** | 0.109.0 | Modern Python web framework |
| **Uvicorn** | 0.27.0 | ASGI server |
| **Pinecone** | 5.0.0 | Vector database client |
| **Sentence Transformers** | ≥2.2.2 | Text embeddings (all-MiniLM-L6-v2) |
| **Transformers** | ≥4.36.0 | Tokenization (GPT-2) |
| **BeautifulSoup4** | ≥4.12.0 | HTML parsing |
| **aiohttp** | ≥3.9.0 | Async HTTP client |
| **Pydantic** | 2.5.3 | Data validation |
| **python-dotenv** | 1.0.0 | Environment management |

### Frontend Stack

| Technology | Version | Purpose |
|-----------|---------|---------|
| **Next.js** | 16.0.1 | React framework |
| **React** | 19.2.0 | UI library |
| **TypeScript** | ^5 | Type safety |
| **Tailwind CSS** | ^4 | Styling framework |
| **react-hot-toast** | ^2.6.0 | Toast notifications |

### ML/AI Components

- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)
- **Tokenizer**: GPT-2 tokenizer
- **Vector Database**: Pinecone Serverless
- **Similarity Metric**: Cosine similarity


## 🤝 Contributing

This is a submission project. For questions or issues:

1. Check the [Troubleshooting](#-troubleshooting) section
2. Review the API documentation at `/docs`
3. Check backend terminal logs for detailed error messages
4. Review frontend browser console for client-side errors

## 📝 License

MIT License - Free to use and modify

## 🙏 Acknowledgments

- **FastAPI** - Modern Python web framework
- **Next.js** - React production framework
- **Pinecone** - Vector database service
- **Hugging Face** - Transformers and Sentence Transformers
- **Tailwind CSS** - Utility-first CSS framework

---

## 🚀 Quick Commands Reference

```bash
# Backend
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
pip install -r requirements.txt
python main.py

# Frontend
cd frontend
npm install
npm run dev

# Access
Backend: http://localhost:8000
Frontend: http://localhost:3000
API Docs: http://localhost:8000/docs
```

---

**Made with ❤️ using FastAPI, Next.js, and Pinecone**

**Happy Searching! 🔍✨**
