from click.testing import CliRunner
from cli import cli
import unittest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import shutil

class TestCli(unittest.TestCase):
    def test_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "Database Backup" in result.output 
    
    
    @patch("core.backup.BackupManager.create_backup")
    def test_backup_command(self, mock_backup):
        mock_backup.return_value = "fake_backup.db"	
        mock_path = Mock(spec=Path)
        mock_path.stat.return_value.st_size = 1234

        mock_backup.return_value = mock_path
        runner = CliRunner()
        result = runner.invoke(cli, [
            "backup",	
            "--db-type", "sqlite",
            "--db-name", "test.db"
        ],
        input="my_secret_password\n"
        )
        
        assert result.exit_code == 0
        assert "Backup completed" in result.output
        
    @patch("core.restore.RestoreManager.restore_full")
    def test_restore(self, mock_restore):
        with tempfile.NamedTemporaryFile(delete=False) as f:
            backup_file = f.name
        runner = CliRunner()
        result = runner.invoke(cli, [
            "restore",
            "--backup-file", backup_file,
            "--db-type", "sqlite",
            "--db-name", "test.db"
        ],
        input="my_secret_password\ny\n",
        
        )
        
        assert result.exit_code == 0


if __name__ == '__main__':
    unittest.main()
