import os
import json
import numpy as np
from database.db_manager import DatabaseManager
from ai.embedding_manager import EmbeddingManager

# Try importing PDF/DOCX readers, failing gracefully if libraries are missing
try:
    import pypdf
except ImportError:
    pypdf = None

try:
    import docx
except ImportError:
    docx = None

class RAGManager:
    """Manages text chunk extraction, embedding vector storage, and query semantic similarity lookup."""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.embed_mgr = EmbeddingManager()
        self._init_rag_table()

    def _init_rag_table(self):
        """Creates the RAG document chunks storage table in SQLite."""
        cursor = self.db.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rag_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_name TEXT,
                chunk_index INTEGER,
                content TEXT,
                embedding_json TEXT
            )
        """)
        self.db.conn.commit()

    def load_and_index_file(self, filepath: str) -> str:
        """Parses a document, splits it into overlapping chunks, computes vectors, and indexes them in SQLite."""
        if not os.path.exists(filepath):
            return f"Error: Target file '{filepath}' not found."
            
        doc_name = os.path.basename(filepath)
        ext = os.path.splitext(filepath)[1].lower()
        content = ""
        
        try:
            if ext in [".txt", ".md"]:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            elif ext == ".pdf":
                if pypdf:
                    reader = pypdf.PdfReader(filepath)
                    content = " ".join(page.extract_text() for page in reader.pages)
                else:
                    return "Error: 'pypdf' not installed. Install pypdf to read PDF files."
            elif ext == ".docx":
                if docx:
                    doc = docx.Document(filepath)
                    content = " ".join(para.text for para in doc.paragraphs)
                else:
                    return "Error: 'python-docx' not installed. Install python-docx to read Word files."
            else:
                return f"Error: Unsupported file format '{ext}'."
                
            if not content.strip():
                return f"Document '{doc_name}' does not contain readable text."
                
            # Split text into overlapping windows
            chunks = self._chunk_text(content, chunk_size=600, overlap=120)
            
            # Clear previous entries for the same document to prevent duplicates
            cursor = self.db.conn.cursor()
            cursor.execute("DELETE FROM rag_documents WHERE doc_name = ?", (doc_name,))
            
            # Generate vectors and write chunks
            for idx, chunk in enumerate(chunks):
                emb = self.embed_mgr.get_embedding(chunk)
                emb_json = json.dumps(emb)
                cursor.execute("""
                    INSERT INTO rag_documents (doc_name, chunk_index, content, embedding_json)
                    VALUES (?, ?, ?, ?)
                """, (doc_name, idx, chunk, emb_json))
                
            self.db.conn.commit()
            return f"Indexed '{doc_name}' into {len(chunks)} searchable semantic segments."
            
        except Exception as e:
            return f"Failed to ingest file '{doc_name}': {e}"

    def _chunk_text(self, text: str, chunk_size: int = 600, overlap: int = 120) -> list:
        """Splits document text into chunks of specified sizes with a sliding overlap window."""
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = start + chunk_size
            chunks.append(text[start:end].strip())
            start += chunk_size - overlap
            
        return [c for c in chunks if len(c) > 10]

    def search_similar_chunks(self, query: str, limit: int = 3) -> list:
        """Queries the vector base using cosine similarity search on text embeddings."""
        query_emb = self.embed_mgr.get_embedding(query)
        query_v = np.array(query_emb)
        
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT doc_name, content, embedding_json FROM rag_documents")
        rows = cursor.fetchall()
        
        matches = []
        for row in rows:
            doc_name = row["doc_name"]
            content = row["content"]
            emb_v = np.array(json.loads(row["embedding_json"]))
            
            # Compute cosine similarity
            dot = np.dot(query_v, emb_v)
            norm_q = np.linalg.norm(query_v)
            norm_e = np.linalg.norm(emb_v)
            score = dot / (norm_q * norm_e) if (norm_q > 0 and norm_e > 0) else 0.0
            
            matches.append({
                "doc_name": doc_name,
                "content": content,
                "score": float(score)
            })
            
        # Sort by similarity score descending
        matches.sort(key=lambda x: x["score"], reverse=True)
        return matches[:limit]
