from datetime import datetime
from pathlib import Path
from typing import Optional
from utils.logging import audit_log, logger, get_handler
from utils.validation import validate_backup_type
import hashlib
from security import SecurityError, validate_path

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
    
