# cli.py
import click
from pathlib import Path
from datetime import datetime
import sys

from core.backup import BackupManager
from core.restore import RestoreManager
from handlers import DatabaseConfig
from utils.logging import logger


@click.group()
def cli():
    """Database Backup & Restore Utility
    
    A secure, production-ready tool for backing up and restoring databases.
    Supports MySQL, PostgreSQL, SQLite, and MongoDB.
    """
    pass


@cli.command()
@click.option('--db-type', 
              type=click.Choice(['mysql', 'postgres', 'sqlite', 'mongodb'], case_sensitive=False),
              required=True,
              help='Database type')
@click.option('--host', 
              default='localhost',
              help='Database host')
@click.option('--port', 
              type=int,
              default=None,
              help='Database port (default: 3306 for MySQL, 5432 for PostgreSQL, 27017 for MongoDB)')
@click.option('--user',
              help='Database username (not required for SQLite)')
@click.option('--password',
              hide_input=True,
              default=None,
              help='Database password (will prompt if not provided)')
@click.option('--db-name',
              required=True,
              help='Database name (for SQLite, path to database file)')
@click.option('--backup-dir',
              default='./backups',
              help='Directory to store backups')
@click.option('--backup-type',
              type=click.Choice(['full', 'incremental'], case_sensitive=False),
              default='full',
              help='Type of backup to perform')
@click.option('--compress',
              is_flag=True,
              help='Compress the backup (deprecated - handlers control compression)')
def backup(db_type, host, port, user, password, db_name, backup_dir, backup_type, compress):
    """Perform a database backup
    
    Examples:
        # MySQL full backup
        python cli.py backup --db-type mysql --user root --db-name mydb
        
        # PostgreSQL backup to custom directory
        python cli.py backup --db-type postgres --user postgres --db-name testdb --backup-dir /backups/postgres
        
        # SQLite backup
        python cli.py backup --db-type sqlite --db-name /path/to/database.db
    """
    try:
        # Validate required parameters
        if db_type != 'sqlite' and not user:
            click.echo("Error: --user is required for non-SQLite databases", err=True)
            sys.exit(1)
        
        if db_type != 'sqlite' and not password:
            password = click.prompt('Password', hide_input=True)
        
        # Create configuration
        config = DatabaseConfig(
            db_type=db_type,
            host=host,
            port=port,
            user=user,
            password=password,
            db_name=db_name
        )
        
        # Create backup manager
        manager = BackupManager(config, backup_dir)
        
        # Perform backup
        click.echo(f"Starting {backup_type} backup for {db_type} database: {db_name}")
        backup_file = manager.create_backup(backup_type=backup_type, compress=compress)
        
        # Display results
        click.echo(f"✓ Backup completed successfully!")
        click.echo(f"  File: {backup_file}")
        click.echo(f"  Size: {backup_file.stat().st_size:,} bytes")
        click.echo(f"  Type: {backup_type}")
        
    except ValueError as e:
        click.echo(f"✗ Configuration error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"✗ Backup failed: {e}", err=True)
        logger.error(f"Backup failed: {e}")
        sys.exit(1)


@cli.command()
@click.option('--backup-file',
              required=False,
              type=click.Path(exists=True),
              help='Path to the backup file to restore (defaults to latest)')
@click.option('--db-type',
              type=click.Choice(['mysql', 'postgres', 'sqlite', 'mongodb'], case_sensitive=False),
              required=True,
              help='Database type')
@click.option('--host',
              default='localhost',
              help='Database host')
@click.option('--port',
              type=int,
              default=None,
              help='Database port')
@click.option('--user',
              help='Database username')
@click.option('--password',
              hide_input=True,
              default=None,
              help='Database password')
@click.option('--db-name',
              required=True,
              help='Database name to restore into')
@click.option('--backup-dir',
              default='./backups',
              help='Backup directory (for metadata lookup)')
@click.option('--skip-verification',
              is_flag=True,
              help='Skip backup integrity verification (dangerous)')
def restore(backup_file, db_type, host, port, user, password, db_name, backup_dir, skip_verification):
    """Restore a database from a backup file
    
    Examples:
        # Full restore
        python cli.py restore --backup-file ./backups/20260413_120000.sql --db-type mysql --user root --db-name mydb
        
        # Skip verification (use with caution)
        python cli.py restore --backup-file ./backups/20260413_120000.dump --db-type postgres --user postgres --db-name testdb --skip-verification
    """
    try:
        # Validate required parameters
        if db_type != 'sqlite' and not user:
            click.echo("Error: --user is required for non-SQLite databases", err=True)
            sys.exit(1)
        
        if db_type != 'sqlite' and not password:
            password = click.prompt('Password', hide_input=True)
        
        # Create configuration
        config = DatabaseConfig(
            db_type=db_type,
            host=host,
            port=port,
            user=user,
            password=password,
            db_name=db_name
        )
        manager = RestoreManager(config, backup_dir)
        if not backup_file:
            backup_manager = BackupManager(config, backup_dir)
            backup_file = backup_manager.get_last_full_backup()
            if not backup_file:
                click.echo("No backups found.", err=True)
                sys.exit(1)

        click.echo(f"Using latest backup: {backup_file}")
        # Create restore manager
        
        backup_path = Path(backup_file)
        
        # Confirm restore action
        click.echo(f"WARNING: This will restore data to database: {db_name}")
        click.echo(f"Backup file: {backup_file}")
        
        if not click.confirm('Do you want to continue?'):
            click.echo("Restore cancelled.")
            return
        
      
        click.echo(f"Starting full restore...")
        manager.restore_full(backup_path, skip_verification=skip_verification)
        
        click.echo(f"✓ Restore completed successfully!")
        
    except ValueError as e:
        click.echo(f"✗ Configuration error: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"✗ Restore failed: {e}", err=True)
        logger.error(f"Restore failed: {e}")
        sys.exit(1)


@cli.command()
@click.option('--db-type',
              type=click.Choice(['mysql', 'postgres', 'sqlite', 'mongodb'], case_sensitive=False),
              required=True,
              help='Database type')
@click.option('--backup-dir',
              default='./backups',
              help='Backup directory to list')
@click.option('--format',
              type=click.Choice(['table', 'json'], case_sensitive=False),
              default='table',
              help='Output format')
def list_backups(db_type, backup_dir, format):
    """List all available backups
    
    Examples:
        # List MySQL backups
        python cli.py list-backups --db-type mysql
        
        # List with JSON output
        python cli.py list-backups --db-type postgres --format json
    """
    try:
        # Create minimal config for restore manager
        config = DatabaseConfig(
            db_type=db_type,
            host='localhost',
            port=None,
            user='dummy',
            password='dummy',
            db_name='dummy'
        )
        
        manager = RestoreManager(config, backup_dir)
        backups = manager.list_available_backups()
        
        if not backups:
            click.echo("No backups found.")
            return
        
        if format == 'json':
            import json
            click.echo(json.dumps(backups, indent=2))
        else:
            # Table format
            click.echo(f"\nFound {len(backups)} backup(s):\n")
            click.echo(f"{'Timestamp':<20} {'Type':<12} {'Size':<12} {'File'}")
            click.echo("-" * 80)
            
            for backup in backups:
                timestamp = backup['timestamp']
                backup_type = backup['type']
                filename = Path(backup['file']).name
                
                click.echo(f"{timestamp:<20} {backup_type:<12} {size:<12} {filename}")
        
    except Exception as e:
        click.echo(f"✗ Failed to list backups: {e}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    cli()
