 #Comprehensive examples showing various backup scenarios including MySQL, PostgreSQL, SQLite, scheduled backups, and verification.

#!/usr/bin/env python3
"""
Basic backup examples for the database backup tool.
Demonstrates common backup scenarios and best practices.
"""

import sys
from pathlib import Path
from datetime import datetime
import os
# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'Database'))

from core.backup import BackupManager
from handlers.mysql import MySQLHandler
from handlers.postgres import PostgresHandler
from handlers.sqlite import SQLiteHandler
from utils.logging import logger


class DatabaseConfig:
    """Simple configuration class for database connections"""
    def __init__(self, db_type, host, port, user, password, db_name):
        self.db_type = db_type
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.db_name = db_name


def example_mysql_full_backup():
    """Example: Full MySQL backup with compression"""
    print("\n=== MySQL Full Backup Example ===")
    
    config = DatabaseConfig(
        db_type='mysql',
        host='localhost',
        port=3306,
        user='rhoone',
        password='abcd1234@',
        db_name='rhoonedb'
    )
    
    backup_dir = './backups/mysql'
    manager = BackupManager(config, backup_dir)
    
    try:
        backup_path = manager.create_backup(backup_type='full', compress=True)
        print(f"✓ Backup completed successfully: {backup_path}")
        print(f"  Timestamp: {datetime.now()}")
        print(f"  Type: Full backup")
        print(f"  Compression: Enabled")
    except Exception as e:
        print(f"✗ Backup failed: {e}")


 


def example_sqlite_backup():
    """Example: SQLite database backup"""
    print("\n=== SQLite Backup Example ===")
    
    config = DatabaseConfig(
        db_type='sqlite',
        host=None,
        port=None,
        user=None,
        password=None,
        db_name='.my_database.db'
    )
    
    backup_dir = './backups/sqlite'
    manager = BackupManager(config, backup_dir)
    
    try:
        backup_path = manager.create_backup(backup_type='full', compress=True)
        print(f"✓ Backup completed: {backup_path}")
        
        # Verify backup integrity
        metadata = manager._load_metadata().get(str(backup_path))
        if manager.handler.verify_backup_integrity(backup_path, metadata):
            print("✓ Backup integrity verified")
        else:
            print("✗ Backup integrity check failed")
    except Exception as e:
        print(f"✗ Backup failed: {e}")


def example_multi_database_backup():
    """Example: Backup multiple databases"""
    print("\n=== Multi-Database Backup Example ===")
    
    databases = [
        {
            'name': 'rhoonedb',
            'config': DatabaseConfig('mysql', 'localhost', 3306, 'rhoone', 'abcd1234@', 'rhoonedb')
        },
        {
            'name': 'rhoonedb',
            'config': DatabaseConfig('mysql', 'localhost', 3306, 'rhoone', 'abcd1234', 'rhoonedb')
        },
        {
            'name': 'rhoonedb',
            'config': DatabaseConfig('postgres', 'localhost', 5432, 'rhoone', 'abcd1234', 'rhoonedb')
        }
    ]
    
    for db in databases:
        try:
            backup_dir = f'./backups/{db["name"]}'
            manager = BackupManager(db['config'], backup_dir)
            backup_path = manager.create_backup(backup_type='full', compress=True)
            print(f"✓ {db['name']}: {backup_path}")
        except Exception as e:
            print(f"✗ {db['name']}: {e}")


if __name__ == '__main__':
    # Run all examples
    example_mysql_full_backup()
    example_sqlite_backup()
    example_multi_database_backup()

