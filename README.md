# 🤖 Refabtor Local

A self-contained AI chat application with vector search, file upload, and code formatting capabilities. Runs entirely on your local machine with all data stored locally.

## ✨ Features

### 1. **Modern Chat Interface**
- Dark theme with JetBrains Mono font
- Markdown rendering with syntax-highlighted code blocks
- Copy buttons for code snippets
- Streamed AI responses

### 2. **Persistent Chat History**
- SQLite-based storage for all conversations
- Session management (create, load, delete chats)
- Automatic chat title generation
- Browse and search through past conversations

### 3. **Vector Search & Semantic Memory**
- FAISS vector index for semantic retrieval
- Automatically embeds chat history and uploaded files
- Context-aware responses using relevant information
- Configurable context window

### 4. **File Upload & Document Processing**
- Support for multiple file formats:
  - Text: `.txt`, `.md`
  - Code: `.py`, `.js`, `.sql`
  - Documents: `.pdf`
  - Data: `.csv`, `.json`
- Automatic parsing, chunking, and embedding
- Files become part of chat context

### 5. **Code Formatting**
- Python code formatting with `black`
- JavaScript formatting with `jsbeautifier`
- Accessible via API and UI

### 6. **LLM Integration**
- OpenAI-compatible API client
- Configurable API base URL for self-hosted models
- Adjustable parameters (temperature, max tokens, top_p)
- Streaming responses

### 7. **Privacy & Security**
- All data stored locally in SQLite
- Vector embeddings saved locally
- API keys stored only in local `config.json`
- No external dependencies except LLM API

## 🚀 Quick Start

### Windows (One-Click Startup)

1. Double-click `start.bat`
2. Wait for dependencies to install
3. Application opens at `http://localhost:5000`

### Manual Startup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python frontend/ui.py
```

## ⚙️ Configuration

### API Setup

1. Open the application at `http://localhost:5000`
2. Click "Settings" in the sidebar
3. Expand "API Configuration"
4. Enter your settings:
   - **API Base URL**: `https://api.openai.com/v1` (or your self-hosted endpoint)
   - **API Key**: Your OpenAI API key
   - **Model**: `gpt-4`, `gpt-3.5-turbo`, etc.
   - **Temperature**: 0.0 (focused) to 2.0 (creative)
   - **Max Tokens**: Maximum response length
5. Click "Save Config"

### Alternative: Environment Variables

Create a `.env` file or set environment variables:

```bash
OPENAI_API_KEY=your-api-key-here
OPENAI_API_BASE=https://api.openai.com/v1
```

## 📁 Project Structure

```
refabtor/
├── backend/
│   ├── main.py              # FastAPI routes
│   ├── db.py                # SQLite schema & CRUD
│   ├── llm_client.py        # LLM client (OpenAI-compatible)
│   ├── vector_index.py      # FAISS embedding & search
│   ├── formatters.py        # Code formatters
│   ├── parsers.py           # File parsers
│   ├── config.py            # Configuration management
│   └── utils.py             # Utilities
├── frontend/
│   └── ui.py                # Gradio chat UI
├── data/
│   ├── refabtor.db          # SQLite database
│   ├── vector_store/        # FAISS index files
│   └── uploads/             # Uploaded files
├── assets/
│   └── css_dark.css         # Dark theme CSS
├── requirements.txt         # Python dependencies
├── start.bat               # Windows startup script
└── README.md               # This file
```

## 🔧 API Endpoints

The FastAPI backend runs on `http://localhost:8000` with the following endpoints:

### Chats
- `GET /api/chats` - List all chats
- `POST /api/chats` - Create new chat
- `DELETE /api/chats/{id}` - Delete chat
- `PUT /api/chats/{id}/title` - Update chat title

### Messages
- `GET /api/chats/{id}/messages` - Get chat messages
- `POST /api/chats/{id}/message` - Send message & get AI response

### Files
- `POST /api/upload` - Upload file for context
- `GET /api/chats/{id}/uploads` - List uploaded files

### Utilities
- `POST /api/format` - Format code (Python/JS)
- `POST /api/search` - Search vector index
- `GET /api/config` - Get configuration
- `POST /api/config` - Update configuration

## 💡 Usage Tips

### Chat Management
- Click "New Chat" to start a fresh conversation
- Enter a Chat ID and click "Load Chat" to resume
- Click "Delete" to remove the current chat

### File Uploads
1. Select files using the file upload widget
2. (Optional) Enter a specific Chat ID
3. Click "Upload" to process files
4. Enable "Use uploaded context" when sending messages

### Code Formatting
1. Expand "Code Formatter" accordion
2. Paste your code
3. Select language (Python/JavaScript)
4. Click "Format Code"

### Context Control
- Toggle "Use uploaded context" to enable/disable semantic search
- The system automatically finds relevant context from:
  - Chat history
  - Uploaded documents
  - Previous conversations

## 🛠️ Development

### Install Development Dependencies

```bash
pip install -r requirements.txt
```

### Run Backend Only

```bash
python backend/main.py
# API available at http://localhost:8000
```

### Run Frontend Only

```bash
python frontend/ui.py
# UI available at http://localhost:5000
```

### Database Location

SQLite database: `data/refabtor.db`

To reset the database, simply delete this file. It will be recreated on next startup.

## 📦 Optional: Create Standalone Executable

Install PyInstaller:

```bash
pip install pyinstaller
```

Build executable:

```bash
pyinstaller --onefile --noconsole --add-data "assets;assets" frontend/ui.py
```

## 🔒 Security Notes

- API keys are stored in `config.json` (local only)
- Never commit `config.json` to version control
- All data remains on your local machine
- Only LLM API calls go to external servers

## 🐛 Troubleshooting

### Application won't start
- Ensure Python 3.8+ is installed
- Check that ports 5000 and 8000 are available
- Verify all dependencies installed: `pip install -r requirements.txt`

### API Key errors
- Verify API key is set in Settings
- Check API base URL is correct
- Ensure you have internet connectivity for LLM calls

### File upload issues
- Check file format is supported
- Verify file is not corrupted
- Ensure `data/uploads/` directory exists

### Vector search not working
- Verify FAISS is installed: `pip install faiss-cpu`
- Check that embeddings are being created (upload files first)
- Ensure API key is configured for embedding model

## 📝 License

This project is provided as-is for local use.

## 🤝 Support

For issues or questions, please check:
1. This README
2. Error messages in the console
3. Backend logs at `http://localhost:8000`

---

**Refabtor Local** - Your private AI assistant, running entirely on your machine.
