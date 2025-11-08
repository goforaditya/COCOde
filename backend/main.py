"""FastAPI backend for Refabtor Local."""
import os
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.config import config
from backend.db import (
    get_db, Chat, Message, Upload,
    ChatCRUD, MessageCRUD, UploadCRUD
)
from backend.llm_client import llm_client
from backend.vector_index import vector_index
from backend.formatters import code_formatter
from backend.parsers import FileParser

app = FastAPI(title="Refabtor Local API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ChatCreate(BaseModel):
    title: str = "New Chat"

class ChatResponse(BaseModel):
    id: int
    title: str
    created_at: datetime

class MessageCreate(BaseModel):
    role: str
    content: str

class MessageResponse(BaseModel):
    id: int
    chat_id: int
    role: str
    content: str
    created_at: datetime

class ChatMessageRequest(BaseModel):
    content: str
    use_context: bool = True

class FormatCodeRequest(BaseModel):
    code: str
    language: str

class ConfigUpdate(BaseModel):
    api_base: Optional[str] = None
    api_key: Optional[str] = None
    model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None

class SearchRequest(BaseModel):
    query: str
    k: int = 5


# Chat endpoints
@app.get("/api/chats", response_model=List[ChatResponse])
async def list_chats(db: Session = Depends(get_db)):
    """List all chats."""
    chats = ChatCRUD.get_all_chats(db)
    return chats

@app.post("/api/chats", response_model=ChatResponse)
async def create_chat(chat: ChatCreate, db: Session = Depends(get_db)):
    """Create a new chat."""
    new_chat = ChatCRUD.create_chat(db, chat.title)
    return new_chat

@app.delete("/api/chats/{chat_id}")
async def delete_chat(chat_id: int, db: Session = Depends(get_db)):
    """Delete a chat."""
    ChatCRUD.delete_chat(db, chat_id)
    return {"message": "Chat deleted successfully"}

@app.put("/api/chats/{chat_id}/title")
async def update_chat_title(chat_id: int, title: str, db: Session = Depends(get_db)):
    """Update chat title."""
    ChatCRUD.update_chat_title(db, chat_id, title)
    return {"message": "Chat title updated"}


# Message endpoints
@app.get("/api/chats/{chat_id}/messages", response_model=List[MessageResponse])
async def get_messages(chat_id: int, db: Session = Depends(get_db)):
    """Get all messages for a chat."""
    messages = MessageCRUD.get_messages(db, chat_id)
    return messages

@app.post("/api/chats/{chat_id}/message")
async def send_message(chat_id: int, request: ChatMessageRequest, db: Session = Depends(get_db)):
    """Send a message and get LLM response."""
    # Save user message
    user_msg = MessageCRUD.create_message(db, chat_id, "user", request.content)
    
    # Get recent messages for context
    recent_messages = MessageCRUD.get_recent_messages(db, chat_id, limit=10)
    recent_messages.reverse()  # Chronological order
    
    # Build context from vector search if enabled
    context_text = ""
    if request.use_context:
        search_results = vector_index.search(request.content, k=config.get("max_context_chunks", 5))
        if search_results:
            context_parts = [f"Context {i+1}: {result['content']}" for i, result in enumerate(search_results)]
            context_text = "\n\n".join(context_parts)
    
    # Build messages for LLM
    llm_messages = []
    
    # System message with context
    if context_text:
        llm_messages.append({
            "role": "system",
            "content": f"You are a helpful AI assistant. Use the following context to answer questions when relevant:\n\n{context_text}"
        })
    else:
        llm_messages.append({
            "role": "system",
            "content": "You are a helpful AI assistant."
        })
    
    # Add recent chat history
    for msg in recent_messages:
        if msg.role != "system":
            llm_messages.append({
                "role": msg.role,
                "content": msg.content
            })
    
    # Get LLM response (streaming)
    response_text = ""
    try:
        for chunk in llm_client.chat_completion_stream(llm_messages):
            response_text += chunk
    except Exception as e:
        response_text = f"Error: {str(e)}"
    
    # Save assistant message
    assistant_msg = MessageCRUD.create_message(db, chat_id, "assistant", response_text)
    
    # Add to vector index for future context
    vector_index.add_text(
        f"User: {request.content}\nAssistant: {response_text}",
        {"source": "chat", "chat_id": chat_id, "message_id": assistant_msg.id}
    )
    
    # Update chat title if first message
    messages_count = len(MessageCRUD.get_messages(db, chat_id))
    if messages_count == 2:  # First user-assistant pair
        # Generate a short title from the first message
        title = request.content[:50] + ("..." if len(request.content) > 50 else "")
        ChatCRUD.update_chat_title(db, chat_id, title)
    
    return {
        "user_message": user_msg,
        "assistant_message": assistant_msg
    }


# Upload endpoints
@app.post("/api/upload")
async def upload_file(chat_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload and process a file."""
    # Save file
    upload_dir = Path("data/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_dir / f"{chat_id}_{file.filename}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Parse file
    file_type, chunks = FileParser.parse_file(str(file_path))
    
    # Save upload record
    upload = UploadCRUD.create_upload(
        db, chat_id, file.filename, str(file_path), file_type
    )
    
    # Add chunks to vector index
    for i, chunk in enumerate(chunks):
        if chunk.strip():
            vector_index.add_text(
                chunk,
                {
                    "source": "upload",
                    "upload_id": upload.id,
                    "file_name": file.filename,
                    "chunk_index": i
                }
            )
    
    return {
        "upload_id": upload.id,
        "file_name": file.filename,
        "file_type": file_type,
        "chunks_processed": len(chunks)
    }

@app.get("/api/chats/{chat_id}/uploads")
async def get_uploads(chat_id: int, db: Session = Depends(get_db)):
    """Get all uploads for a chat."""
    uploads = UploadCRUD.get_uploads(db, chat_id)
    return uploads


# Code formatting endpoint
@app.post("/api/format")
async def format_code(request: FormatCodeRequest):
    """Format code."""
    formatted_code, error = code_formatter.format_code(request.code, request.language)
    
    if error:
        return {"formatted": False, "code": request.code, "error": error}
    else:
        return {"formatted": True, "code": formatted_code, "error": ""}


# Search endpoint
@app.post("/api/search")
async def search_context(request: SearchRequest):
    """Search vector index for context."""
    results = vector_index.search(request.query, k=request.k)
    return {"results": results}


# Config endpoints
@app.get("/api/config")
async def get_config():
    """Get current configuration (without exposing API key)."""
    return {
        "api_base": config.get("api_base"),
        "model": config.get("model"),
        "temperature": config.get("temperature"),
        "max_tokens": config.get("max_tokens"),
        "api_key_set": bool(config.get("api_key"))
    }

@app.post("/api/config")
async def update_config(updates: ConfigUpdate):
    """Update configuration."""
    update_dict = updates.dict(exclude_unset=True)
    config.update(update_dict)
    
    # Reinitialize LLM client with new config
    llm_client._initialize_client()
    
    return {"message": "Configuration updated successfully"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Refabtor Local API", "status": "running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
