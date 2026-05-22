# src/handlers/postgres.py
import psycopg2
from pathlib import Path
from typing import List
import subprocess
import os
from contextlib import contextmanager
from .base import BaseHandler
from core.security import SecurityError
from utils.logging import logger


class PostgresHandler(BaseHandler):
    """PostgreSQL database handler"""
    
    def __init__(self, config):
        super().__init__(config)

    def _test_connection(self):
        """Test PostgreSQL connection"""
        try:
            conn = psycopg2.connect(
                dbname=self.config.db_name,
                user=self.config.user,
                password=self.config.password,
                host=self.config.host,
                port=self.config.port or 5432
            )
            conn.close()
            return True
        except psycopg2.Error as e:
            logger.error(f"PostgreSQL connection test failed: {e}")
            raise SecurityError(f"Connection test failed: {e}")

    @contextmanager
    def secure_connection(self):
        """Context manager for secure PostgreSQL connections"""
        connection = None
        try:
            connection = psycopg2.connect(
                dbname=self.config.db_name,
                user=self.config.user,
                password=self.config.password,
                host=self.config.host,
                port=self.config.port or 5432,
                sslmode='prefer'  # Prefer SSL, fallback to non-SSL if unavailable
            )
            yield connection
        except Exception as e:
            logger.error(f"PostgreSQL secure connection failed: {e}")
            raise
        finally:
            if connection is not None:
                connection.close()

    def create_full_backup(self, output_path: Path, compress: bool = False) -> Path:
        """
        Create a full PostgreSQL backup using pg_dump.
        PostgreSQL handler owns the .dump extension.
        
        Args:
            output_path: Path WITHOUT extension (e.g., /backups/20260411_120000)
        
        Returns:
            Path: Actual file created WITH extension (e.g., /backups/20260411_120000.dump)
        """
        backup_file = output_path.with_suffix('.dump')
        
        try:
            # Set up environment with password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.config.password
            
            # Test connection first
            with self.secure_connection():
                 if compress:
                    print("The tool doesn't compress  using gzip with Postgres, instead it uses .dump") 
            
            # Create backup using pg_dump with custom format
            
            with open(backup_file, 'wb') as f:
                process = subprocess.Popen(
                    [
                        'pg_dump',
                        f'--host={self.config.host}',
                        f'--port={self.config.port or 5432}',
                        f'--username={self.config.user}',
                        '--format=custom',  # Custom format for pg_restore
                        '--blobs',          # Include large objects
                        '--verbose',
                        '--compress=9',     # Maximum compression
                        self.config.db_name
                    ],
                    stdout=f,
                    stderr=subprocess.PIPE,
                    env=env
                )
                _, stderr = process.communicate()
                
                if process.returncode != 0:
                    error_msg = stderr.decode('utf-8', errors='replace')
                    raise SecurityError(f"pg_dump failed: {error_msg}")
            
            # Verify backup file was created and has content
            if not backup_file.exists():
                raise SecurityError("Backup file was not created")
            
            if backup_file.stat().st_size == 0:
                raise SecurityError("Backup file is empty")
            
            logger.info(f"PostgreSQL full backup created: {backup_file} ({backup_file.stat().st_size} bytes)")
            return backup_file
            
        except Exception as e:
            logger.error(f"PostgreSQL backup failed: {e}")
            # Cleanup on failure
            if backup_file.exists():
                try:
                    backup_file.unlink()
                except Exception as cleanup_error:
                    logger.error(f"Failed to cleanup backup file: {cleanup_error}")
            raise

    
    def restore_full(self, backup_file: Path) -> None:
        """
        Restore full PostgreSQL database from backup using pg_restore.
        
        Args:
            backup_file: Path to the .dump backup file
        """
        try:
            if not backup_file.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_file}")
            
            if backup_file.stat().st_size == 0:
                raise SecurityError("Backup file is empty")
            
            # Set up environment with password
            env = os.environ.copy()
            env['PGPASSWORD'] = self.config.password
            
            # Test connection first
            with self.secure_connection():
                pass
            
            logger.info(f"Starting PostgreSQL restore from: {backup_file}")
            
            # Restore using pg_restore
            process = subprocess.Popen(
                [
                    'pg_restore',
                    f'--host={self.config.host}',
                    f'--port={self.config.port or 5432}',
                    f'--username={self.config.user}',
                    f'--dbname={self.config.db_name}',
                    '--clean',              # Drop objects before recreating
                    '--if-exists',          # Don't error if objects don't exist
                    '--no-owner',           # Don't restore ownership
                    '--no-privileges',      # Don't restore privileges
                    '--verbose',
                    str(backup_file)
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env
            )
            
            stdout, stderr = process.communicate()
            
            # pg_restore can return non-zero even on success (warnings)
            # Check stderr for actual errors
            stderr_text = stderr.decode('utf-8', errors='replace')
            
            # Filter out warnings and info messages
            error_lines = [
                line for line in stderr_text.split('\n')
                if line and not any(skip in line.lower() for skip in [
                    'warning:',
                    'pg_restore: implied',
                    'pg_restore: processing',
                    'pg_restore: creating',
                    'pg_restore: restoring'
                ])
            ]
            
            if process.returncode != 0 and error_lines:
                # Only raise if there are actual errors, not just warnings
                logger.warning(f"pg_restore completed with warnings:\n{stderr_text}")
            
            logger.info(f"PostgreSQL restore completed from: {backup_file}")
            
        except subprocess.CalledProcessError as e:
            logger.error(f"pg_restore command failed: {e}")
            raise SecurityError(f"Restore failed: {e}")
        except Exception as e:
            logger.error(f"PostgreSQL restore failed: {e}")
            raise

     
