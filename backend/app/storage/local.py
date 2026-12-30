import os
import aiofiles
from uuid import uuid4
from app.config import settings

class LocalStorage:
    def __init__(self):
        self.storage_path = settings.LOCAL_STORAGE_PATH
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)

    async def save_file(self, content: bytes, file_name: str) -> str:
        """
        Saves file content to the local storage directory.
        Returns the full path to the saved file.
        """
        safe_file_name = f"{uuid4()}_{os.path.basename(file_name)}"
        file_path = os.path.join(self.storage_path, safe_file_name)
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
            
        return file_path

    async def read_file(self, file_path: str) -> bytes:
        """
        Reads a file from the local storage directory.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found at {file_path}")
            
        async with aiofiles.open(file_path, 'rb') as f:
            return await f.read()

storage_client = LocalStorage()