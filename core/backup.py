# src/core/backup.py
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict
import os
import json
import hashlib

from utils.logging import audit_log, logger
from utils.validation import validate_backup_type
from handlers import get_handler
from .security import validate_path, SecurityError

class BackupMetadata:
    """Metadata for a single backup"""
    def __init__(self, backup_type: str, timestamp: datetime, backup_file: Path):
        self.backup_type = validate_backup_type(backup_type)
        self.timestamp = timestamp
        self.backup_file = backup_file
        self.checksum = None

    def generate_checksum(self) -> str:
        """Generate SHA-256 checksum of the actual backup file"""
        if not self.backup_file.exists():
            raise FileNotFoundError(f"Backup file not found: {self.backup_file}")
        
        sha256_hash = hashlib.sha256()
        
        if self.backup_file.is_file():
            with open(self.backup_file, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
        elif self.backup_file.is_dir():
            for file_path in sorted(self.backup_file.rglob('*')):
                if file_path.is_file():
                    with open(file_path, "rb") as f:
                        for byte_block in iter(lambda: f.read(4096), b""):
                            sha256_hash.update(byte_block)
        else:
            raise ValueError(f"Invalid backup file type: {self.backup_file}")
            
        return sha256_hash.hexdigest()


class BackupManager:
    """
    Orchestrates backup operations.
    
    Responsibilities:
    - Manages backup directory
    - Generates backup names/timestamps
    - Calls appropriate handler methods
    - Tracks metadata and checksums
    - Handles backup types (full/incremental)
    """
    
    def __init__(self, config, backup_dir: str):
        self.handler = get_handler(config)
        self.config = config 
        self.backup_dir = self._validate_backup_dir(Path(backup_dir))
        self.metadata_file = self.backup_dir / 'backup_metadata.json'

    def _validate_backup_dir(self, backup_dir: Path) -> Path:
        """Validate and secure backup directory"""
        try:
            backup_dir.mkdir(parents=True, exist_ok=True)
            os.chmod(backup_dir, 0o700)
            
            if backup_dir.is_symlink():
                raise SecurityError("Backup directory cannot be a symlink")
                
            return backup_dir
        except Exception as e:
            logger.error(f"Backup directory validation failed: {e}")
            raise

    def _load_metadata(self) -> Dict:
        """Load backup metadata from file"""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {}

    def _save_metadata(self, metadata_dict: Dict) -> None:
        """Save backup metadata to file"""
        with open(self.metadata_file, 'w') as f:
            json.dump(metadata_dict, f, indent=2, default=str)

    @audit_log
    def create_backup(self, backup_type: str = 'full', compress: bool = False) -> Path:
        """
        Create a backup (delegates to handler).
        
        Args:
            backup_type: Type of backup ('full' or 'incremental')
            compress: Whether to compress the backup (DEPRECATED - handlers now control compression)
        
        BackupManager decides: WHEN, WHERE, WHAT TYPE
        Handler decides: HOW, FILE FORMAT, EXTENSION
        
        Note: The compress parameter is kept for backward compatibility but is now
        ignored. Handlers control their own compression settings.
        """
        actual_backup_file = None
        try:
            
            
            # Manager generates the timestamp and base path
            timestamp = datetime.now()
            output_path = self.backup_dir / timestamp.strftime('%Y%m%d_%H%M%S')
            
            validate_path(output_path)
            
            # Call appropriate handler method based on type
            if backup_type == 'full':
                print('full sqlite3')
                actual_backup_file = Path(self.handler.create_full_backup(output_path, compress=compress))
                print("actual_backup_file", actual_backup_file)
            
            else:
                raise ValueError(f"Unsupported backup type: {backup_type}")
            
            # Validate handler created the file
            if not actual_backup_file.exists():
                raise SecurityError(f"Handler failed to create backup: {actual_backup_file}")
            
             # Create and verify metadata
            metadata = BackupMetadata(backup_type, timestamp, actual_backup_file)
            metadata.checksum = metadata.generate_checksum()
            
            if not self.handler.verify_backup_integrity(actual_backup_file, metadata):
                raise SecurityError("Backup integrity verification failed")
            
            # Save metadata
            all_metadata = self._load_metadata()
            all_metadata[str(actual_backup_file)] = {
                'type': backup_type,
                'timestamp': timestamp.isoformat(),
                'checksum': metadata.checksum,
                'file': str(actual_backup_file),
                "db_type": self.config.db_type,
            }
            self._save_metadata(all_metadata)
            
            logger.info(f"Backup completed: {actual_backup_file}")
            return actual_backup_file
                
        except Exception as e:
            logger.error(f"Backup operation failed: {e}")
            # Cleanup
            if actual_backup_file and actual_backup_file.exists():
                try:
                    if actual_backup_file.is_file():
                        actual_backup_file.unlink()
                    elif actual_backup_file.is_dir():
                        import shutil
                        shutil.rmtree(actual_backup_file)
                except Exception as cleanup_error:
                    logger.error(f"Cleanup failed: {cleanup_error}")
            raise

        
    def get_last_full_backup(self) -> Optional[Path]:
        """
        Get the most recent full backup (public method).
        
        Returns:
            Path to the most recent full backup, or None if no backups exist
        """
        return self._get_last_full_backup()

    def _get_last_full_backup(self):
        meta = self._load_metadata()
        backups = [
            (path, info) for path, info in meta.items()
            if info.get("db_type") == self.config.db_type
        ]
        print(self.config.db_type)	
        if not backups:
            return None

        return Path(max(backups, key=lambda x: x[1]["timestamp"])[0])

    def list_backups(self) -> List[Dict]:
        """List all available backups"""
        metadata = self._load_metadata()
        backups = []
        
        for file_path, info in metadata.items():
            if Path(file_path).exists():
                backups.append({
                    'file': file_path,
                    'type': info['type'],
                    'timestamp': info['timestamp'],
                    'checksum': info['checksum']
                })
        
        return sorted(backups, key=lambda x: x['timestamp'], reverse=True)

    def get_backup_info(self, backup_file: Path) -> Optional[Dict]:
        """Get metadata for a specific backup file"""
        metadata = self._load_metadata()
        backup_key = str(backup_file)
        return metadata.get(backup_key)
