"""File parsers for various document types."""
import json
import csv
from pathlib import Path
from typing import List, Tuple
import fitz  # PyMuPDF


class FileParser:
    """Parse different file types into text chunks."""
    
    @staticmethod
    def parse_file(file_path: str) -> Tuple[str, List[str]]:
        """
        Parse file and return (file_type, chunks).
        
        Args:
            file_path: Path to the file
            
        Returns:
            Tuple of (file_type, list of text chunks)
        """
        path = Path(file_path)
        extension = path.suffix.lower()
        
        if extension == '.pdf':
            return 'pdf', FileParser._parse_pdf(file_path)
        elif extension == '.txt':
            return 'txt', FileParser._parse_text(file_path)
        elif extension == '.md':
            return 'md', FileParser._parse_text(file_path)
        elif extension in ['.py', '.js', '.sql']:
            return extension[1:], FileParser._parse_code(file_path)
        elif extension == '.csv':
            return 'csv', FileParser._parse_csv(file_path)
        elif extension == '.json':
            return 'json', FileParser._parse_json(file_path)
        else:
            return 'unknown', FileParser._parse_text(file_path)
    
    @staticmethod
    def _parse_pdf(file_path: str) -> List[str]:
        """Parse PDF file."""
        chunks = []
        try:
            doc = fitz.open(file_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    chunks.append(f"[Page {page_num + 1}]\n{text}")
            doc.close()
        except Exception as e:
            chunks.append(f"Error parsing PDF: {str(e)}")
        return chunks
    
    @staticmethod
    def _parse_text(file_path: str) -> List[str]:
        """Parse text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            # Split by paragraphs or line breaks
            chunks = [chunk.strip() for chunk in content.split('\n\n') if chunk.strip()]
            if not chunks:
                chunks = [content]
            return chunks
        except Exception as e:
            return [f"Error parsing text file: {str(e)}"]
    
    @staticmethod
    def _parse_code(file_path: str) -> List[str]:
        """Parse code file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            # Keep code as single chunk or split by functions/classes
            return [content]
        except Exception as e:
            return [f"Error parsing code file: {str(e)}"]
    
    @staticmethod
    def _parse_csv(file_path: str) -> List[str]:
        """Parse CSV file."""
        chunks = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader, None)
                if headers:
                    chunks.append(f"CSV Headers: {', '.join(headers)}")
                
                for i, row in enumerate(reader):
                    if i < 100:  # Limit to first 100 rows
                        chunks.append(', '.join(row))
                    else:
                        break
        except Exception as e:
            chunks.append(f"Error parsing CSV: {str(e)}")
        return chunks
    
    @staticmethod
    def _parse_json(file_path: str) -> List[str]:
        """Parse JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            # Convert JSON to readable text
            formatted = json.dumps(data, indent=2)
            return [formatted]
        except Exception as e:
            return [f"Error parsing JSON: {str(e)}"]
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks."""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
        
        return chunks
