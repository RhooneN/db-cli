# src/handlers/base.py
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from contextlib import contextmanager
import secrets
import hashlib
import hmac

class BaseHandler(ABC):
    def __init__(self, config):
        self.config = config
        self.encryption_key = self._setup_encryption()
        
    def _setup_encryption(self):
        return secrets.token_bytes(32)
    
    @abstractmethod
    def _test_connection(self):
        """Test database connection"""
        pass
        
    @abstractmethod
    @contextmanager
    def secure_connection(self):
        """Context manager for secure database connections"""
        pass
    
    # ============ BACKUP METHODS ============
    @abstractmethod
    def create_full_backup(self, output_path: Path) -> Path:
        """
        Create a full backup at the specified path.
        Handler owns the file extension and structure.
        
        Args:
            output_path: Path WITHOUT extension (e.g., /backups/20260411_120000)
        
        Returns:
            Path: Actual file created WITH extension (e.g., /backups/20260411_120000.sql)
        """
        pass
    
   
    
    # ============ RESTORE METHODS ============
    @abstractmethod
    def restore_full(self, backup_file: Path, compress: bool = False) -> None:
        """Restore full database from exact backup file"""
        pass
        
   
    
    # ============ VERIFICATION ============
    def verify_backup_integrity(self, backup_file: Path, metadata) -> bool:
        """Verify backup file integrity using checksum"""
        try:
            if not backup_file.exists():
                return False
            
            sha256_hash = hashlib.sha256()
            
            if backup_file.is_file():
                with open(backup_file, "rb") as f:
                    for byte_block in iter(lambda: f.read(4096), b""):
                        sha256_hash.update(byte_block)
            elif backup_file.is_dir():
                for file_path in sorted(backup_file.rglob('*')):
                    if file_path.is_file():
                        with open(file_path, "rb") as f:
                            for byte_block in iter(lambda: f.read(4096), b""):
                                sha256_hash.update(byte_block)
            else:
                return False
            
            current_checksum = sha256_hash.hexdigest()
            return hmac.compare_digest(current_checksum, metadata.checksum)
        except Exception:
            return False 
