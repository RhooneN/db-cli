# src/handlers/mysql.py
import mysql.connector
from pathlib import Path
from typing import List
import subprocess
from contextlib import contextmanager
from .base import BaseHandler
from core.security import SecurityError
from utils.logging import logger
import gzip

class MySQLHandler(BaseHandler):
    def __init__(self, config):
        super().__init__(config)
        
    def _test_connection(self):
        try:
            conn = mysql.connector.connect(
                host=self.config.host,
                user=self.config.user,
                password=self.config.password,
                database=self.config.db_name
            )
            is_connected = conn.is_connected()
            conn.close()
            return is_connected
        except mysql.connector.Error as e:
            logger.error(f"MySQL connection test failed: {e}")
            raise SecurityError(f"Connection test failed: {e}")

    @contextmanager
    def secure_connection(self):
        connection = None
        try:
            connection = mysql.connector.connect(
                host=self.config.host,
                user=self.config.user,
                password=self.config.password,
                database=self.config.db_name,
                ssl_disabled=False
            )
            yield connection
        except Exception as e:
            logger.error(f"MySQL secure connection failed: {e}")
            raise
        finally:
            if connection is not None:
                connection.close()

    def create_full_backup(self, output_path: Path, compress: bool = False) -> Path:
        backup_file = output_path.with_suffix('.sql')

        try:
            with self.secure_connection():
                if compress:
                    compressed_file = backup_file.with_suffix('.sql.gz')

                    with open(compressed_file, 'wb') as f_out:
                        p1 = subprocess.Popen(
                            [
                                'mysqldump',
                                f'--host={self.config.host}',
                                f'--user={self.config.user}',
                                f'--password={self.config.password}',
                                '--single-transaction',
                                '--quick',
                                '--routines',
                                '--triggers',
                                self.config.db_name
                            ],
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE
                        )

                        p2 = subprocess.Popen(
                            ['gzip'],
                            stdin=p1.stdout,
                            stdout=f_out
                        )

                        p1.stdout.close()
                        _, stderr = p1.communicate()
                        p2.wait()

                        if p1.returncode != 0:
                            raise Exception(f"mysqldump failed: {stderr.decode()}")

                    logger.info(f"MySQL compressed backup: {compressed_file}")
                    return compressed_file

                else:
                    with open(backup_file, 'wb') as f:
                        process = subprocess.Popen(
                            [
                                'mysqldump',
                                f'--host={self.config.host}',
                                f'--user={self.config.user}',
                                f'--password={self.config.password}',
                                '--single-transaction',
                                '--quick',
                                '--routines',
                                '--triggers',
                                self.config.db_name
                            ],
                            stdout=f,
                            stderr=subprocess.PIPE
                        )

                        _, stderr = process.communicate()

                        if process.returncode != 0:
                            raise Exception(f"Backup failed: {stderr.decode()}")

                    logger.info(f"MySQL backup created: {backup_file}")
                    return backup_file

        except Exception as e:
            logger.error(f"MySQL backup failed: {e}")
            if backup_file.exists():
                backup_file.unlink()
            raise

    def restore_full(self, backup_file: Path) -> None:
        """
        Restore full MySQL database with automatic decompression.
        
        Automatically detects .gz files and streams decompression.
        
        Args:
            backup_file: Path to backup file (.sql or .sql.gz)
        """
        try:
            if not backup_file.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_file}")
            
            if backup_file.stat().st_size == 0:
                raise SecurityError("Backup file is empty")
            
            with self.secure_connection():
                is_compressed = backup_file.suffix == '.gz'
                
                if is_compressed:
                    # Stream: gunzip | mysql
                    logger.info(f"Restoring compressed MySQL backup (streaming): {backup_file}")
                    
                    # Open gzip file for reading
                    with gzip.open(backup_file, 'rb') as gz_file:
                        process = subprocess.Popen(
                            [
                                'mysql',
                                f'--host={self.config.host}',
                                f'--user={self.config.user}',
                                f'--password={self.config.password}',
                                self.config.db_name
                            ],
                            stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE
                        )
                        
                        # Stream decompressed data to mysql
                        for chunk in iter(lambda: gz_file.read(8192), b''):
                            process.stdin.write(chunk)
                        
                        process.stdin.close()
                        process.wait()
                        
                        if process.returncode != 0:
                            stderr = process.stderr.read().decode('utf-8', errors='replace')
                            raise SecurityError(f"Restore failed: {stderr}")
                else:
                    # Standard uncompressed restore
                    logger.info(f"Restoring MySQL backup: {backup_file}")
                    
                    with open(backup_file, 'rb') as f:
                        process = subprocess.Popen(
                            [
                                'mysql',
                                f'--host={self.config.host}',
                                f'--user={self.config.user}',
                                f'--password={self.config.password}',
                                self.config.db_name
                            ],
                            stdin=f,
                            stderr=subprocess.PIPE
                        )
                        _, stderr = process.communicate()
                        
                        if process.returncode != 0:
                            raise SecurityError(f"Restore failed: {stderr.decode()}")
            
            logger.info(f"MySQL restore completed from: {backup_file}")
            
        except Exception as e:
            logger.error(f"MySQL restore failed: {e}")
            raise
