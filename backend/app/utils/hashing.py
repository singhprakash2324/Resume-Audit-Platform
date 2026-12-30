import hashlib

def hash_text_content(content: str) -> str:
    """Generates a SHA-256 hash for a given text content."""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()

def hash_file_content(content: bytes) -> str:
    """Generates a SHA-256 hash for a given file content (bytes)."""
    return hashlib.sha256(content).hexdigest()