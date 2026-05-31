# Healthcare AI Assistant

A retrieval-augmented generation (RAG) system for healthcare document Q&A. Upload medical PDFs and ask questions—the system extracts text using PyPDF and Gemini OCR, chunks the content, embeds it, and retrieves relevant passages to generate accurate answers using Google Gemini.

## Tech Stack

### Backend
- FastAPI 
- LangChain for RAG pipeline orchestration
- FAISS for vector search
- SQLite for ingestion logs and session management
- Google Gemini 2.5 Flash for LLM and OCR
- Sentence Transformers for embeddings (all-MiniLM-L6-v2)
- SQLAlchemy for ORM

### Frontend (USING CLAUDE/GPT)
- Next.js 14.2.3
- React 18
- TypeScript
- Tailwind CSS
- Axios for API calls




### Backend
```
pip install -r requirements.txt
```

Set environment variables in `.env`:
```
GEMINI_API_KEY=your_api_key
VECTOR_STORE_DIR=./vector_store
DATA_DIR=./data
DATABASE_URL=sqlite:///./healthcare.db
```

Run the server:
```
uvicorn app.main:app --reload
```

### Frontend
```
cd frontend
npm install
npm run dev
```

## API Endpoints

- `POST /ingest` - Upload PDF file for ingestion
- `GET /ingestions` - List all ingestion logs
- `POST /ask` - Query the knowledge base
- `DELETE /session/{session_id}` - Clear chat history
- `GET /health` - Health check

## Features

- Multi-page PDF ingestion with automatic text extraction and OCR
- Semantic search over chunked documents using FAISS
- Conversational Q&A with chat history
- Session-based conversation tracking
- Ingestion audit logs with extraction statistics
