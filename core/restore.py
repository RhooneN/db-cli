# src/core/restore.py
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import json

from utils.logging import audit_log, logger
from handlers import get_handler
from .security import validate_path, sanitize_input, SecurityError
from .backup import BackupMetadata, BackupManager


class RestoreManager:
    """
    Orchestrates restore operations.
    
    Responsibilities:
    - Validates restore input (path, existence, security)
    - Resolves actual backup file location
    - Retrieves and validates metadata
    - Verifies backup integrity (delegates to handler)
    - Calls appropriate handler restore method
    - Handles restore modes (full / partial / point-in-time)
    - Logs and handles errors
    
    Does NOT:
    - Execute actual database restore commands (handler does)
    - Compute checksums (handler does)
    - Know database-specific restore logic (handler does)
    """
    
    def __init__(self, config, backup_dir: str):
        self.handler = get_handler(config)
        self.backup_dir = Path(backup_dir)
        self.metadata_file = self.backup_dir / 'backup_metadata.json'

    def _load_metadata(self) -> Dict:
        """Load backup metadata from file"""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {}

    def _validate_backup_file(self, backup_file: Path) -> Path:
        """
        Validate backup file exists and is secure.
        Returns the validated path.
        """
        if not backup_file.exists():
            raise FileNotFoundError(f"Backup file not found: {backup_file}")
        
        validate_path(backup_file)
        return backup_file

    def _get_metadata_for_backup(self, backup_file: Path) -> Optional[Dict]:
        """
        Retrieve metadata for a specific backup file.
        Returns None if no metadata found.
        """
        metadata_dict = self._load_metadata()
        backup_key = str(backup_file)
        
        if backup_key not in metadata_dict:
            logger.warning(f"No metadata found for backup: {backup_file}")
            return None
        
        metadata_info = metadata_dict[backup_key]
        
        # Verify stored file path matches
        if metadata_info.get('file') != backup_key:
            logger.warning(f"File path mismatch in metadata: expected {backup_key}, found {metadata_info.get('file')}")
        
        return metadata_info

    def _verify_integrity(self, backup_file: Path, metadata_info: Dict) -> bool:
        """
        Verify backup integrity by delegating to handler.
        Returns True if valid, False otherwise.
        """
        try:
            # Reconstruct metadata object
            metadata = BackupMetadata(
                metadata_info['type'],
                datetime.fromisoformat(metadata_info['timestamp']),
                backup_file
            )
            metadata.checksum = metadata_info['checksum']
            
            # Delegate verification to handler
            return self.handler.verify_backup_integrity(backup_file, metadata)
        except Exception as e:
            logger.error(f"Integrity verification failed: {e}")
            return False

    @audit_log
    def restore_full(self, backup_file: Path, skip_verification: bool = False) -> None:
        """
        Restore full database from backup file.
        
        Args:
            backup_file: Path to the backup file
            skip_verification: Skip integrity check (dangerous, use only for testing)
        """
        backup_file = Path(backup_file)
        try:
            # Step 1: Validate input
            backup_file = self._validate_backup_file(backup_file)
            
            # Step 2: Retrieve metadata
            metadata_info = self._get_metadata_for_backup(backup_file)
            
            # Step 3: Verify integrity (unless skipped)
            if not skip_verification:
                if metadata_info is None:
                    logger.warning("No metadata found - proceeding without integrity verification")
                    logger.warning("This is potentially unsafe. Use skip_verification=True to suppress this warning.")
                else:
                    if not self._verify_integrity(backup_file, metadata_info):
                        raise SecurityError("Backup integrity verification failed")
                    logger.info("Backup integrity verified successfully")
            
            # Step 4: Delegate restore to handler
            logger.info(f"Starting full restore from: {backup_file}")
            self.handler.restore_full(backup_file)
            logger.info(f"Restore completed successfully from: {backup_file}")
                
        except Exception as e:
            logger.error(f"Restore operation failed: {e}")
            raise

    

    def _find_backup_for_timestamp(self, target_timestamp: datetime) -> tuple[Path, Dict]:
        """
        Find the most recent backup before target timestamp.
        
        Returns:
            tuple: (backup_file_path, metadata_info)
        """
        metadata_dict = self._load_metadata()
        
        # Find all backups before target timestamp
        suitable_backups = []
        for file_path, info in metadata_dict.items():
            backup_time = datetime.fromisoformat(info['timestamp'])
            backup_path = Path(file_path)
            
            if backup_time <= target_timestamp and backup_path.exists():
                suitable_backups.append((backup_time, backup_path, info))
        
        if not suitable_backups:
            raise ValueError(f"No backup found before {target_timestamp}")
        
        # Sort by timestamp descending and get the most recent one
        suitable_backups.sort(key=lambda x: x[0], reverse=True)
        _, backup_file, metadata_info = suitable_backups[0]
        
        return backup_file, metadata_info

    def list_available_backups(self) -> List[Dict]:
        """
        List all available backups with their metadata.
        
        Returns:
            List of backup info dictionaries, sorted by timestamp (newest first)
        """
        metadata_dict = self._load_metadata()
        backups = []
        
        for file_path, info in metadata_dict.items():
            backup_path = Path(file_path)
            if backup_path.exists():
                backups.append({
                    'file': file_path,
                    'type': info['type'],
                    'timestamp': info['timestamp'],
                    'checksum': info['checksum'],
                })
            else:
                logger.warning(f"Backup file in metadata but not found: {file_path}")
        
        return sorted(backups, key=lambda x: x['timestamp'], reverse=True)

    
    def verify_backup(self, backup_file: Path) -> bool:
        """
        Verify a backup file's integrity without restoring.
        
        Args:
            backup_file: Path to the backup file to verify
            
        Returns:
            bool: True if backup is valid, False otherwise
        """
        try:
            # Step 1: Validate file exists
            backup_file = self._validate_backup_file(backup_file)
            
            # Step 2: Retrieve metadata
            metadata_info = self._get_metadata_for_backup(backup_file)
            
            if metadata_info is None:
                logger.warning(f"No metadata found for backup: {backup_file}")
                return False
            
            # Step 3: Verify integrity
            is_valid = self._verify_integrity(backup_file, metadata_info)
            
            if is_valid:
                logger.info(f"✓ Backup verification successful: {backup_file}")
            else:
                logger.error(f"✗ Backup verification failed: {backup_file}")
            
            return is_valid
            
        except FileNotFoundError as e:
            logger.error(f"✗ Backup file not found: {e}")
            return False
        except SecurityError as e:
            logger.error(f"✗ Security validation failed: {e}")
            return False
        except Exception as e:
            logger.error(f"✗ Backup verification error: {e}")
            return False

     
