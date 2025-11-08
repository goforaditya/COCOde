# Refabtor Local

## Overview

Refabtor Local is a self-contained AI chat application that runs entirely on your local machine. It combines conversational AI with semantic search capabilities, allowing users to chat with an LLM while maintaining context through vector embeddings of chat history and uploaded documents. All data is stored locally in SQLite, with FAISS handling vector search for semantic retrieval. The application features a modern dark-themed interface built with Gradio and a FastAPI backend that manages chat sessions, file uploads, and code formatting.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Architecture
- **Frontend**: Gradio-based web interface with dark theme and JetBrains Mono font
- **Backend**: FastAPI REST API server handling business logic
- **Data Layer**: SQLite database with SQLAlchemy ORM for structured data storage
- **Vector Store**: FAISS index for semantic search with local pickle-based metadata storage

**Rationale**: This decoupled architecture separates concerns between presentation (Gradio UI), business logic (FastAPI), and data persistence (SQLite + FAISS). The backend runs on a separate thread, allowing the UI to communicate via HTTP requests. This design enables future extensibility, such as replacing the UI or adding additional API clients.

### Database Design
- **SQLAlchemy ORM** with three core models:
  - `Chat`: Represents chat sessions with title and timestamps
  - `Message`: Stores individual messages linked to chats (role, content)
  - `Upload`: Tracks uploaded files associated with chats
- **Relationships**: One-to-many between Chat and Messages/Uploads with cascade deletion

**Rationale**: SQLite provides zero-configuration local storage suitable for single-user applications. The relational model with foreign keys ensures data integrity and enables efficient querying of conversation history. Cascade deletion automatically cleans up orphaned records.

### Vector Search & Embeddings
- **FAISS (Facebook AI Similarity Search)** with IndexFlatL2 for exact L2 distance search
- **OpenAI Embeddings API** (text-embedding-3-small, 1536 dimensions)
- Embeddings stored in binary FAISS index with separate pickle file for metadata
- Context retrieval: Top-k chunks based on semantic similarity to current query

**Rationale**: FAISS provides fast, memory-efficient similarity search without external dependencies. The flat L2 index prioritizes accuracy over speed, suitable for smaller datasets typical in chat applications. Storing metadata separately allows flexible querying while keeping the index compact.

### LLM Integration
- **OpenAI-compatible API client** supporting custom base URLs
- Configurable parameters: model, temperature, max_tokens, top_p
- Streaming response support for real-time chat experience
- Environment variable and config file support for API credentials

**Rationale**: Using the OpenAI client library with configurable base URLs allows users to connect to self-hosted models (e.g., LocalAI, Ollama) while maintaining a consistent interface. Streaming responses improve perceived performance by displaying tokens as they're generated.

### File Processing Pipeline
- **Multi-format support**: PDF (PyMuPDF), text/markdown, code (Python/JS/SQL), CSV, JSON
- **Chunking strategy**: Configurable chunk size (default 500 chars) with overlap (50 chars)
- **Processing flow**: Upload → Parse → Chunk → Embed → Index → Store metadata

**Rationale**: Supporting multiple formats makes the application versatile for different use cases. Chunking with overlap ensures semantic boundaries aren't lost between chunks, improving retrieval quality. The pipeline design allows easy addition of new file types.

### Code Formatting Service
- **Python**: Black formatter with default configuration
- **JavaScript**: jsbeautifier with 2-space indentation
- Accessible via both API endpoints and UI integration

**Rationale**: Integrating code formatters provides immediate utility for developers using the chat for code-related tasks. Black and jsbeautifier are industry-standard tools with sensible defaults, requiring minimal configuration.

### Configuration Management
- **JSON-based config file** (`config.json`) for persistent settings
- **Environment variable fallbacks** for sensitive data (API keys)
- Default values ensure application works out-of-the-box

**Rationale**: JSON configuration is human-readable and easily editable. Environment variable support enables deployment flexibility without committing secrets to version control. Defaults prevent crashes from missing configuration.

### Threading Model
- FastAPI backend runs in separate thread started by Gradio
- Single-threaded SQLite with `check_same_thread=False`
- HTTP communication between UI and backend

**Rationale**: This approach simplifies deployment to a single process while maintaining separation of concerns. SQLite's thread-safety settings allow cross-thread access, acceptable for single-user applications with low concurrency.

## External Dependencies

### LLM Provider
- **OpenAI API** (or compatible alternatives)
- Required for: Chat completions and text embeddings
- Configuration: API key and base URL in config.json or environment variables
- Models: Configurable (default: gpt-4 for chat, text-embedding-3-small for embeddings)

### Python Libraries
- **gradio** (4.0.0+): Web UI framework
- **fastapi** (0.104.0+): REST API framework
- **uvicorn**: ASGI server for FastAPI
- **sqlalchemy** (2.0.0+): ORM for database operations
- **faiss-cpu** (1.7.4+): Vector similarity search
- **openai** (1.0.0+): LLM and embedding client
- **black** (23.11.0+): Python code formatter
- **jsbeautifier** (1.14.0+): JavaScript code formatter
- **PyMuPDF** (1.23.0+): PDF parsing
- **python-dotenv** (1.0.0+): Environment variable management
- **aiofiles** (23.2.0+): Async file operations
- **requests** (2.31.0+): HTTP client for API calls

### Local Storage
- **SQLite database**: `data/refabtor.db` for structured data
- **FAISS index**: `data/vector_store/faiss.index` for vector embeddings
- **Metadata store**: `data/vector_store/metadata.pkl` for chunk metadata
- **Uploads directory**: File storage location (configured in Upload model)

### No External Services Required
All processing, storage, and indexing happens locally. The only external dependency is the LLM API endpoint, which can be self-hosted using compatible frameworks like LocalAI or Ollama.