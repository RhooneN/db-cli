from pymongo import MongoClient
from pathlib import Path
from typing import List
from .base import BaseHandler
from core.security import SecurityError
from utils.logging import logger
from contextlib import contextmanager 

class MongoDBHandler(BaseHandler):
    def __init__(self, config):
        super().__init__(config) 
        self.config = config
         

    def _test_connection(self):
        try:
            with MongoClient(
                host=self.config.host,
                port=self.config.port,
                username=self.config.user,
                password=self.config.password,
                ssl=True
            ) as client:
                client.admin.command('ping')
                return True
        except Exception as e:
            logger.error(f"MongoDB connection test failed: {e}")
            raise SecurityError(f"Connection test failed: {e}")
    @contextmanager
    def secure_connection(self):
        try:
            client = MongoClient(
                host=self.config.host,
                port=self.config.port,
                username=self.config.user,
                password=self.config.password,
                ssl=False,
                # ~ tls=self.config.use_ssl 
            )
            yield client
        except Exception as e:
            logger.error(f"MongoDB secure connection failed: {e}")
            raise
        finally:
            if 'client' in locals():
                client.close()

    def create_full_backup(self, backup_path: Path):
        try:
            with self.secure_connection() as client:
                process = subprocess.Popen(
                    [
                        'mongodump',
                        f'--host={self.config.host}',
                        f'--port={self.config.port}',
                        f'--username={self.config.user}',
                        f'--password={self.config.password}',
                        f'--db={self.config.db_name}',
                        f'--out={backup_path}',
                        '--ssl',
                        '--sslAllowInvalidCertificates'
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                _, stderr = process.communicate()
                if process.returncode != 0:
                    raise SecurityError(f"Backup failed: {stderr.decode()}")
        except Exception as e:
            logger.error(f"MongoDB backup failed: {e}")
            raise
            
    def restore_full(self, backup_path: Path) -> None:
        """Perform full database restore"""
        try:
            process = subprocess.Popen(
                [
                    'mongorestore',
                    f'--host={self.config.host}',
                    f'--port={self.config.port}',
                    f'--username={self.config.user}',
                    f'--password={self.config.password}',
                    f'--db={self.config.db_name}',
                    '--drop',
                    '--ssl',
                    '--sslAllowInvalidCertificates',
                    str(backup_path)
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            _, stderr = process.communicate()
            if process.returncode != 0:
                raise SecurityError(f"Restore failed: {stderr.decode()}")
        except Exception as e:
            logger.error(f"MongoDB restore failed: {e}")
            raise

     
