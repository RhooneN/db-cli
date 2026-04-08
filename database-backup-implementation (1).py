# src/handlers/base.py
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from contextlib import contextmanager

class BaseHandler(ABC):
    @abstractmethod
    def __init__(self, config):
        pass
        
    @abstractmethod
    def _test_connection(self):
        pass
        
    @contextmanager
    @abstractmethod
    def secure_connection(self):
        pass
        
    @abstractmethod
    def verify_backup_integrity(self, backup_path: Path, metadata) -> bool:
        pass
        
    @abstractmethod
    def restore_specific_objects(self, backup_path: Path, objects: List[str]) -> None:
        pass

# src/core/security.py
import hashlib
import hmac
import secrets
import os
from pathlib import Path
from typing import Optional

class SecurityError(Exception):
    """Custom exception for security-related errors"""
    pass

def validate_path(path: Path) -> None:
    """Validate path is safe and within allowed directories"""
    try:
        real_path = path.resolve()
        if not str(real_path).startswith(str(Path.cwd())):
            raise SecurityError("Path traversal detected")
        
        if path.suffix.lower() in {'.exe', '.dll', '.sh', '.bat'}:
            raise SecurityError("Invalid file extension")
        
        if path.exists():
            mode = os.stat(path).st_mode
            if mode & 0o777 != 0o600:
                raise SecurityError("Unsafe file permissions")
                
    except Exception as e:
        logger.error(f"Path validation failed: {e}")
        raise

def sanitize_input(value: str) -> str:
    """Sanitize input to prevent injection attacks"""
    dangerous_chars = [';', '--', '/*', '*/', 'xp_', '$', '\\']
    sanitized = value
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '')
    return sanitized

# src/core/backup.py
from datetime import datetime
from pathlib import Path
from typing import Optional
from utils.logging import audit_log
from utils.validation import validate_backup_type

class BackupMetadata:
    def __init__(self, backup_type: str, timestamp: datetime, parent_backup: Optional[str] = None):
        self.backup_type = validate_backup_type(backup_type)
        self.timestamp = timestamp
        self.parent_backup = parent_backup
        self.changes = {}
        self.checksum = None
        self.encryption_key = None

    def generate_checksum(self, backup_path: Path) -> str:
        """Generate SHA-256 checksum of backup file"""
        sha256_hash = hashlib.sha256()
        with open(backup_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

class BackupManager:
    def __init__(self, config, backup_dir: str):
        self.handler = get_handler(config)
        self.backup_dir = self._validate_backup_dir(Path(backup_dir))
        self.metadata_file = self.backup_dir / 'backup_metadata.json'

    @audit_log
    def backup(self, backup_type: str = 'full', compress: bool = False) -> Path:
        """Perform secure backup operation"""
        try:
            timestamp = datetime.now()
            backup_path = self.backup_dir / f"{timestamp.strftime('%Y%m%d_%H%M%S')}"
            
            validate_path(backup_path)
            
            with self.handler.secure_connection():
                if backup_type in ['incremental', 'differential']:
                    self._perform_partial_backup(backup_path, backup_type)
                else:
                    self._perform_full_backup(backup_path)

                metadata = self._create_backup_metadata(backup_path, backup_type, timestamp)
                
                if not self.handler.verify_backup_integrity(backup_path, metadata):
                    raise SecurityError("Backup integrity verification failed")
                
                return backup_path
                
        except Exception as e:
            logger.error(f"Backup operation failed: {e}")
            if 'backup_path' in locals() and backup_path.exists():
                backup_path.unlink()
            raise

# src/utils/logging.py
import logging
from functools import wraps
from typing import Callable

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('DatabaseBackup')

def audit_log(func: Callable) -> Callable:
    """Decorator to log security-relevant operations"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            logger.info(f"Starting {func.__name__} operation")
            result = func(*args, **kwargs)
            logger.info(f"Completed {func.__name__} operation successfully")
            return result
        except Exception as e:
            logger.error(f"Failed {func.__name__} operation: {e}")
            raise
    return wrapper

# src/utils/validation.py
class ValidationError(Exception):
    """Custom exception for data validation errors"""
    pass

def validate_backup_type(backup_type: str) -> str:
    """Validate backup type"""
    valid_types = {'full', 'incremental', 'differential'}
    if backup_type.lower() not in valid_types:
        raise ValidationError(f"Invalid backup type. Must be one of: {valid_types}")
    return backup_type.lower()

def validate_config(config) -> None:
    """Validate database configuration"""
    if not config.db_type or not config.db_name:
        raise ValidationError("Database type and name are required")
        
    if config.db_type.lower() not in {'mysql', 'postgres', 'sqlite', 'mongodb'}:
        raise ValidationError("Unsupported database type")
        
    if config.db_type.lower() != 'sqlite':
        if not config.host or not config.user or not config.password:
            raise ValidationError("Host, user, and password are required for non-SQLite databases")


