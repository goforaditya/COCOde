"""Database models and CRUD operations for Refabtor Local."""
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session

# Database setup
DATABASE_PATH = Path("data/refabtor.db")
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Chat(Base):
    """Chat session model."""
    __tablename__ = "chats"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="New Chat")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    messages = relationship("Message", back_populates="chat", cascade="all, delete-orphan")
    uploads = relationship("Upload", back_populates="chat", cascade="all, delete-orphan")


class Message(Base):
    """Chat message model."""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id"))
    role = Column(String)  # user, assistant, system
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    chat = relationship("Chat", back_populates="messages")


class Upload(Base):
    """Uploaded file model."""
    __tablename__ = "uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id"))
    file_name = Column(String)
    file_path = Column(String)
    file_type = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    chat = relationship("Chat", back_populates="uploads")


class Embedding(Base):
    """Embedding storage for vector search."""
    __tablename__ = "embeddings"
    
    id = Column(Integer, primary_key=True, index=True)
    source = Column(String)  # chat, upload, doc
    ref_id = Column(Integer)  # Reference to chat_id, upload_id, etc.
    content = Column(Text)
    embedding = Column(LargeBinary)  # Serialized numpy array
    created_at = Column(DateTime, default=datetime.utcnow)


# Create all tables
Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CRUD Operations
class ChatCRUD:
    """CRUD operations for chats."""
    
    @staticmethod
    def create_chat(db: Session, title: str = "New Chat") -> Chat:
        """Create a new chat."""
        chat = Chat(title=title)
        db.add(chat)
        db.commit()
        db.refresh(chat)
        return chat
    
    @staticmethod
    def get_chat(db: Session, chat_id: int) -> Optional[Chat]:
        """Get chat by ID."""
        return db.query(Chat).filter(Chat.id == chat_id).first()
    
    @staticmethod
    def get_all_chats(db: Session) -> List[Chat]:
        """Get all chats."""
        return db.query(Chat).order_by(Chat.created_at.desc()).all()
    
    @staticmethod
    def delete_chat(db: Session, chat_id: int):
        """Delete a chat."""
        chat = db.query(Chat).filter(Chat.id == chat_id).first()
        if chat:
            db.delete(chat)
            db.commit()
    
    @staticmethod
    def update_chat_title(db: Session, chat_id: int, title: str):
        """Update chat title."""
        chat = db.query(Chat).filter(Chat.id == chat_id).first()
        if chat:
            chat.title = title
            db.commit()


class MessageCRUD:
    """CRUD operations for messages."""
    
    @staticmethod
    def create_message(db: Session, chat_id: int, role: str, content: str) -> Message:
        """Create a new message."""
        message = Message(chat_id=chat_id, role=role, content=content)
        db.add(message)
        db.commit()
        db.refresh(message)
        return message
    
    @staticmethod
    def get_messages(db: Session, chat_id: int) -> List[Message]:
        """Get all messages for a chat."""
        return db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.created_at).all()
    
    @staticmethod
    def get_recent_messages(db: Session, chat_id: int, limit: int = 10) -> List[Message]:
        """Get recent messages for context."""
        return db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.created_at.desc()).limit(limit).all()


class UploadCRUD:
    """CRUD operations for uploads."""
    
    @staticmethod
    def create_upload(db: Session, chat_id: int, file_name: str, file_path: str, file_type: str) -> Upload:
        """Create a new upload record."""
        upload = Upload(chat_id=chat_id, file_name=file_name, file_path=file_path, file_type=file_type)
        db.add(upload)
        db.commit()
        db.refresh(upload)
        return upload
    
    @staticmethod
    def get_uploads(db: Session, chat_id: int) -> List[Upload]:
        """Get all uploads for a chat."""
        return db.query(Upload).filter(Upload.chat_id == chat_id).all()


class EmbeddingCRUD:
    """CRUD operations for embeddings."""
    
    @staticmethod
    def create_embedding(db: Session, source: str, ref_id: int, content: str, embedding: bytes) -> Embedding:
        """Create a new embedding."""
        emb = Embedding(source=source, ref_id=ref_id, content=content, embedding=embedding)
        db.add(emb)
        db.commit()
        db.refresh(emb)
        return emb
    
    @staticmethod
    def get_embeddings(db: Session, source: Optional[str] = None, ref_id: Optional[int] = None) -> List[Embedding]:
        """Get embeddings by source and/or ref_id."""
        query = db.query(Embedding)
        if source:
            query = query.filter(Embedding.source == source)
        if ref_id:
            query = query.filter(Embedding.ref_id == ref_id)
        return query.all()
