#Unit tests for restore functionality 

import unittest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import shutil

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from core.restore import RestoreManager
from core.security import SecurityError
from utils.validation import ValidationError


class TestRestoreManager(unittest.TestCase):
    """Test cases for RestoreManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.backup_dir = Path(self.temp_dir) / 'backups'
        self.backup_dir.mkdir(parents=True)
        
        self.mock_config = Mock()
        self.mock_config.db_type = 'mysql'
        self.mock_config.db_name = 'test_db'
        self.mock_config.host = 'localhost'
    
    def tearDown(self):
        """Clean up test fixtures"""
        if Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
            
    @patch('core.restore.validate_path')
    @patch('core.restore.get_handler')
    def test_restore_with_valid_backup(self, mock_get_handler, mock_validate_path):
        """Test restore operation with valid backup"""
        backup_file = self.backup_dir / 'backup.sql'
        backup_file.touch()
        
        mock_handler = Mock()
        mock_validate_path.return_value = None
        
        mock_handler.secure_connection.return_value.__enter__ = Mock()
        mock_handler.secure_connection.return_value.__exit__ = Mock()
        mock_handler.verify_backup_integrity.return_value = True
        mock_get_handler.return_value = mock_handler
        
        manager = RestoreManager(self.mock_config, str(self.backup_dir))
        
		
        manager.restore_full(backup_file)
    
    @patch('core.restore.get_handler')
    def test_restore_with_missing_backup(self, mock_get_handler):
        """Test restore fails with missing backup file"""
        backup_file = self.backup_dir / 'nonexistent.sql'
        
        manager = RestoreManager(self.mock_config, str(self.backup_dir))
        
        with self.assertRaises(FileNotFoundError):
            manager.restore_full(backup_file)
    
    @patch('core.restore.get_handler')
    def test_restore_with_corrupted_backup(self, mock_get_handler):
        """Test restore fails with corrupted backup"""
        backup_file = self.backup_dir / 'backup.sql'
        backup_file.touch()
        
        mock_handler = Mock()
        mock_handler.verify_backup_integrity.return_value = False
        mock_get_handler.return_value = mock_handler
        
        manager = RestoreManager(self.mock_config, str(self.backup_dir))
        
        with patch.object(manager, '_load_metadata') as mock_load:
            mock_load.return_value = {str(backup_file): Mock()}
            
            with self.assertRaises(SecurityError):
                manager.restore_full(backup_file)
    
@patch("core.restore.RestoreManager.restore_full")
def test_restore(mock_restore):
    runner = CliRunner()
    result = runner.invoke(cli, [
        "restore",
        "--backup-file", "fake.sql",
        "--db-type", "sqlite",
        "--db-name", "test.db"
    ])

    assert result.exit_code == 0


if __name__ == '__main__':
    unittest.main()

