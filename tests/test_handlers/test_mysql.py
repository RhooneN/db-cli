 #Unit tests for MySQL handler

import unittest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

import sys

from handlers.mysql import MySQLHandler
from utils.validation import ValidationError


class TestMySQLHandler(unittest.TestCase):
    """Test cases for MySQL database handler"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.mock_config = Mock()
        self.mock_config.db_type = 'mysql'
        self.mock_config.host = 'localhost'
        self.mock_config.port = 3306
        self.mock_config.user = 'test_user'
        self.mock_config.password = 'test_pass'
        self.mock_config.db_name = 'test_db'
    
    @patch('handlers.mysql.mysql.connector.connect')
    def test_connection_success(self, mock_connect):
        """Test successful database connection"""
        mock_connection = Mock()
        mock_connect.return_value = mock_connection
        
        handler = MySQLHandler(self.mock_config)
        handler._test_connection()
        
        mock_connect.assert_called_once()
    
    @patch('handlers.mysql.mysql.connector.connect')
    def test_connection_failure(self, mock_connect):
        """Test connection failure handling"""
        mock_connect.side_effect = Exception("Connection failed")
        
        handler = MySQLHandler(self.mock_config)
        
        with self.assertRaises(Exception):
            handler._test_connection()
    
  
    
    @patch('handlers.mysql.subprocess.Popen')
    def test_backup_execution(self, mock_popen):
        mock_process = Mock()
        mock_process.communicate.return_value = (b"", b"")  # stdout, stderr
        mock_process.returncode = 0

        mock_popen.return_value = mock_process
        

        handler = MySQLHandler(self.mock_config)
        backup_path = Path('/tmp/backup.sql')

        with patch.object(handler, 'secure_connection'):
            handler.create_full_backup(backup_path)

            mock_popen.assert_called_once()
            call_args = mock_popen.call_args[0][0]
            self.assertIn('mysqldump', call_args)
    
    @patch('handlers.mysql.subprocess.Popen')
    def test_restore_execution(self, mock_popen):
        """Test restore command execution"""
        mock_process = Mock()
        mock_process.communicate.return_value = (b"", b"")  # stdout, stderr
        mock_process.returncode = 0

        mock_popen.return_value = mock_process
        
        handler = MySQLHandler(self.mock_config)
        backup_path = Path('/tmp/backup.sql')
       
        backup_path.write_text("fake backup content")
        
        with patch.object(handler, 'secure_connection'):
            handler.restore_full(backup_path)
            
            mock_popen.assert_called_once()
            # Verify mysql command was called
            call_args = mock_popen.call_args[0][0]
            self.assertIn('mysql', call_args)


if __name__ == '__main__':
    unittest.main()

