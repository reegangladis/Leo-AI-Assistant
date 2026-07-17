import os
import zipfile
import re
import xml.etree.ElementTree as ET

class DocumentReader:
    """Zero-dependency extractor for plain text from PDF, DOCX, XLSX, PPTX, TXT, and MD files."""
    
    @staticmethod
    def read_file(filepath: str) -> str:
        """Determines file type and extracts printable text."""
        if not os.path.exists(filepath):
            return f"Error: File '{filepath}' not found."
            
        ext = os.path.splitext(filepath)[1].lower()
        
        try:
            if ext in [".txt", ".md", ".json", ".py", ".html", ".css", ".js"]:
                return DocumentReader._read_plain_text(filepath)
            elif ext == ".docx":
                return DocumentReader._read_docx(filepath)
            elif ext == ".xlsx":
                return DocumentReader._read_xlsx(filepath)
            elif ext == ".pptx":
                return DocumentReader._read_pptx(filepath)
            elif ext == ".pdf":
                return DocumentReader._read_pdf_fallback(filepath)
            else:
                return f"Unsupported file format: {ext}"
        except Exception as e:
            return f"Error reading document: {e}"

    @staticmethod
    def _read_plain_text(filepath: str) -> str:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    @staticmethod
    def _read_docx(filepath: str) -> str:
        """Parses DOCX text content directly from XML nodes inside zip container."""
        text = []
        with zipfile.ZipFile(filepath) as z:
            xml_content = z.read("word/document.xml")
            root = ET.fromstring(xml_content)
            # Namespace for Word processing ML
            namespaces = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            for para in root.findall('.//w:p', namespaces):
                para_text = []
                for run in para.findall('.//w:t', namespaces):
                    if run.text:
                        para_text.append(run.text)
                text.append("".join(para_text))
        return "\n".join(text)

    @staticmethod
    def _read_xlsx(filepath: str) -> str:
        """Extracts text strings from Excel spreadsheets without external dependencies."""
        text = []
        with zipfile.ZipFile(filepath) as z:
            try:
                xml_content = z.read("xl/sharedStrings.xml")
                root = ET.fromstring(xml_content)
                namespaces = {'ns': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
                for t in root.findall('.//ns:t', namespaces):
                    if t.text:
                        text.append(t.text)
            except KeyError:
                pass
        return " | ".join(text)

    @staticmethod
    def _read_pptx(filepath: str) -> str:
        """Extracts slide text elements from PowerPoint presentations."""
        text = []
        with zipfile.ZipFile(filepath) as z:
            slide_files = [f for f in z.namelist() if f.startswith("ppt/slides/slide")]
            namespaces = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
            for slide_file in sorted(slide_files):
                xml_content = z.read(slide_file)
                root = ET.fromstring(xml_content)
                slide_text = []
                for t in root.findall('.//a:t', namespaces):
                    if t.text:
                        slide_text.append(t.text)
                if slide_text:
                    text.append(f"[Slide] " + " ".join(slide_text))
        return "\n".join(text)

    @staticmethod
    def _read_pdf_fallback(filepath: str) -> str:
        """Reads PDF files. Tries to import pypdf; if not present, extracts text chunks via regex scan."""
        try:
            import pypdf
            reader = pypdf.PdfReader(filepath)
            text = []
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    text.append(t)
            return "\n".join(text)
        except ImportError:
            with open(filepath, "rb") as f:
                content = f.read()
            matches = re.findall(b'\\(([^)]+)\\)', content)
            text_blocks = []
            for match in matches:
                try:
                    decoded = match.decode('ascii', errors='ignore')
                    if len(decoded) > 3 and all(32 <= ord(c) < 127 for c in decoded):
                        text_blocks.append(decoded)
                except Exception:
                    pass
            if text_blocks:
                return " ".join(text_blocks)
            return "Please install pypdf to read this PDF file completely: 'pip install pypdf'."
