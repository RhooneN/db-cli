#src/handlers/sqlite.py
import sqlite3
import shutil
from pathlib import Path
from typing import List
from .base import BaseHandler
from core.security import SecurityError
from utils.logging import logger
from contextlib import contextmanager 

class SQLiteHandler(BaseHandler):
    def __init__(self, config):
        super().__init__(config) 
        self.config = config
        self.db_path = Path(config.db_name)
         

    def _test_connection(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("SELECT 1")
                return True
        except sqlite3.Error as e:
            logger.error(f"SQLite connection test failed: {e}")
            raise SecurityError(f"Connection test failed: {e}")
    @contextmanager
    def secure_connection(self):
        try:
            connection = sqlite3.connect(self.db_path)
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA synchronous=NORMAL")
            yield connection
        except Exception as e:
            logger.error(f"SQLite secure connection failed: {e}")
            raise
        finally:
            if 'connection' in locals():
                connection.close()

    def create_full_backup(self, output_path: Path, compress: bool = False) -> Path:
        backup_path = output_path.with_suffix('.db')

        try:
            with self.secure_connection() as conn:
                backup = sqlite3.connect(str(backup_path))
                conn.backup(backup)
                backup.close()

            if compress:
                import gzip

                compressed_path = backup_path.with_suffix('.db.gz')

                with open(backup_path, 'rb') as f_in, gzip.open(compressed_path, 'wb') as f_out:
                    while chunk := f_in.read(8192):
                        f_out.write(chunk)

                backup_path.unlink()
                return compressed_path

            return backup_path

        except Exception as e:
            logger.error(f"SQLite backup failed: {e}")
            raise
            
     
            
    def restore_full(self, backup_path: Path) -> None:
        try:
            if not backup_path.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_path}")

            temp_path = None

            # Handle compressed backups
            if backup_path.suffix == '.gz':
                import gzip
                import tempfile

                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
                temp_path = Path(temp_file.name)

                with gzip.open(backup_path, 'rb') as f_in, open(temp_path, 'wb') as f_out:
                    while chunk := f_in.read(8192):
                        f_out.write(chunk)

                actual_backup = temp_path
            else:
                actual_backup = backup_path

            # Now restore from actual SQLite file
            with sqlite3.connect(str(actual_backup)) as backup_conn:
                with self.secure_connection() as target_conn:

                    # Drop all tables safely (your version is wrong btw)
                    cursor = target_conn.cursor()
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                    tables = cursor.fetchall()

                    for (table_name,) in tables:
                        target_conn.execute(f'DROP TABLE IF EXISTS "{table_name}"')
    
                    target_conn.commit()
    
                    # Restore
                    backup_conn.backup(target_conn)

        # Cleanup temp file
            if temp_path and temp_path.exists():
                temp_path.unlink()

        except Exception as e:
            logger.error(f"SQLite restore failed: {e}")
            raise
