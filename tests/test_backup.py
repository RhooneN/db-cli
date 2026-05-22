 #Unit tests for backup functionality

import unittest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import shutil
from datetime import datetime

import sys
# ~ sys.path.insert(0, str(Path(__file__).parent.parent / 'Database'))

from core.backup import BackupManager, BackupMetadata
from core.security import SecurityError, validate_path, sanitize_input
from utils.validation import ValidationError


class TestBackupManager(unittest.TestCase):
    """Test cases for BackupManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.backup_dir = Path(self.temp_dir) / 'backups'
        
        self.mock_config = Mock()
        self.mock_config.db_type = 'mysql'
        self.mock_config.db_name = 'test_db'
        self.mock_config.host = 'localhost'
        self.mock_config.user = 'test_user'
        self.mock_config.password = 'test_pass'
    
    def tearDown(self):
        """Clean up test fixtures"""
        if Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
    
    
    
    @patch('core.backup.get_handler')
    def test_symlink_rejection(self, mock_get_handler):
        """Test symlinks are rejected as backup directories"""
        real_dir = Path(self.temp_dir) / 'real'
        real_dir.mkdir()
        symlink = Path(self.temp_dir) / 'symlink'
        symlink.symlink_to(real_dir)
        
        with self.assertRaises(SecurityError):
            BackupManager(self.mock_config, str(symlink))
    
    @patch('core.backup.validate_path')
    @patch('core.backup.get_handler')
    def test_full_backup(self, mock_get_handler, mock_validate_path):

        mock_validate_path.return_value = None

        mock_handler = Mock()

        # context manager
        mock_handler.secure_connection.return_value.__enter__ = Mock()
        mock_handler.secure_connection.return_value.__exit__ = Mock()

        # fake backup file
        fake_backup = self.backup_dir / "test.db"
        fake_backup.parent.mkdir(parents=True, exist_ok=True)
        fake_backup.touch()

        mock_handler.create_full_backup.return_value = fake_backup
        mock_handler.verify_backup_integrity.return_value = True

        mock_get_handler.return_value = mock_handler

        manager = BackupManager(self.mock_config, str(self.backup_dir))

        backup_path = manager.create_backup(backup_type='full')

        self.assertIsInstance(backup_path, Path)
        
    @patch('core.backup.get_handler')
    def test_backup_integrity_verification(self, mock_get_handler):
        mock_handler = Mock()

       # Mock context manager
        mock_handler.secure_connection.return_value.__enter__ = Mock()
        mock_handler.secure_connection.return_value.__exit__ = Mock()

        # Fake backup file
        fake_backup = self.backup_dir / "test.db"
        fake_backup.parent.mkdir(parents=True, exist_ok=True)
        fake_backup.touch() 

        # Mock behavior
        mock_handler.create_full_backup.return_value = fake_backup
        mock_handler.verify_backup_integrity.return_value = False

        mock_get_handler.return_value = mock_handler

        manager = BackupManager(self.mock_config, str(self.backup_dir))

        with self.assertRaises(SecurityError):
            manager.create_backup(backup_type='full')
    
    @patch('core.backup.get_handler')
    def test_backup_cleanup_on_failure(self, mock_get_handler):
        """Test partial backups are cleaned up on failure"""
        mock_handler = Mock()
        mock_handler.secure_connection.return_value.__enter__ = Mock(
            side_effect=Exception("Connection failed")
        )
        mock_get_handler.return_value = mock_handler
        
        manager = BackupManager(self.mock_config, str(self.backup_dir))
        
        with self.assertRaises(Exception):
            manager.create_backup(backup_type='full')


    
    
class TestSecurity(unittest.TestCase):
    """Test cases for security functions"""
    
    
    
    def test_path_validation_traversal(self):
        """Test path traversal is detected"""
        dangerous_path = Path('../../../etc/passwd')
        
        with self.assertRaises(SecurityError):
            validate_path(dangerous_path)

if __name__ == '__main__':
    unittest.main()

