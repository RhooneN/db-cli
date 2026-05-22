

# Database Backup & Restore Tool 

A secure, production-ready database backup and restore utility supporting MySQL, PostgreSQL, SQLite, and MongoDB. Built with enterprise-grade security, integrity verification, and streaming compression.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🚀 Features

### Core Capabilities
- ✅ **Multiple Database Support**: MySQL, PostgreSQL, SQLite, MongoDB
- ✅ **Backup Types**: Full and incremental backups
- ✅ **Streaming Compression**: Memory-efficient gzip compression
- ✅ **Integrity Verification**: SHA-256 checksums for all backups
- ✅ **Point-in-Time Recovery**: Restore to specific timestamps
- ✅ **Selective Restore**: Restore individual tables/collections
- ✅ **Security-First Design**: Input sanitization, path validation, secure permissions

### Security Features
- 🔒 Path traversal protection
- 🔒 SQL injection prevention
- 🔒 Secure file permissions (0o600)
- 🔒 Password prompting (no plain text in command history)
- 🔒 Integrity verification before restore
- 🔒 Audit logging for all operations

### Advanced Features
- 📦 Automatic compression/decompression detection
- 🔄 Metadata tracking and management
- 📊 Backup inventory and listing
- ⚡ Streaming operations for large databases
- 🛡️ Connection security (SSL/TLS support)
- 📝 Comprehensive logging

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
  - [CLI Commands](#cli-commands)
  - [Python API](#python-api)
- [Configuration](#configuration)
- [Database-Specific Notes](#database-specific-notes)
- [Architecture](#architecture)
- [Testing](#testing)
- [Security Considerations](#security-considerations)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## 🔧 Installation

### Prerequisites

**System Requirements:**
- Python 3.8 or higher
- Database client tools installed:
  - **MySQL**: `mysqldump`, `mysql`
  - **PostgreSQL**: `pg_dump`, `pg_restore`
  - **MongoDB**: `mongodump`, `mongorestore`
  - **SQLite**: Built into Python

**Python Dependencies:**
```bash
pip install -r requirements.txt
```

**requirements.txt:**
```
click>=8.0.0
mysql-connector-python>=8.0.0
psycopg2-binary>=2.9.0
pymongo>=4.0.0
```

### Installation Steps

```bash
# Clone the repository
git clone https://github.com/RhooneN/db-cli.git
cd Database

# Install dependencies
pip install -r requirements.txt

# Verify installation
python cli.py --help
```

### Docker Installation (Optional)

```bash
docker build -t db-backup-tool .
docker run -v $(pwd)/backups:/backups db-backup-tool backup --db-type mysql --db-name mydb
```

## 🚀 Quick Start

### MySQL Backup & Restore

```bash
# Create a full backup
python cli.py backup \
  --db-type mysql \
  --user root \
  --db-name production_db \
  --backup-dir ./backups

# List available backups
python cli.py list-backups --db-type mysql

# Restore from backup
python cli.py restore \
  --backup-file ./backups/20260413_120000.sql \
  --db-type mysql \
  --user root \
  --db-name production_db
```

### PostgreSQL Backup & Restore

```bash
# Create compressed backup
python cli.py backup \
  --db-type postgres \
  --user postgres \
  --db-name mydb \
  --compress

# Verify backup integrity
python cli.py verify \
  --backup-file ./backups/20260413_120000.dump.gz \
  --db-type postgres

# Restore specific tables
python cli.py restore \
  --backup-file ./backups/20260413_120000.dump \
  --db-type postgres \
  --user postgres \
  --db-name mydb \
  --tables users,orders
```

### SQLite Backup & Restore

```bash
# Backup SQLite database
python cli.py backup \
  --db-type sqlite \
  --db-name /path/to/database.db \
  --backup-dir ./backups

# Restore
python cli.py restore \
  --backup-file ./backups/20260413_120000.db \
  --db-type sqlite \
  --db-name /path/to/database.db
```

## 📖 Usage

### CLI Commands

#### `backup` - Create Database Backup

```bash
python cli.py backup [OPTIONS]

Options:
  --db-type [mysql|postgres|sqlite|mongodb]  Database type (required)
  --host TEXT                                 Database host (default: localhost)
  --port INTEGER                              Database port
  --user TEXT                                 Database username
  --password TEXT                             Database password (will prompt)
  --db-name TEXT                              Database name (required)
  --backup-dir TEXT                           Backup directory (default: ./backups)
  --backup-type [full|incremental]            Backup type (default: full)
  --compress                                  Enable compression
  --help                                      Show help message
```

**Examples:**

```bash
# MySQL full backup with compression
python cli.py backup --db-type mysql --user root --db-name mydb --compress

# PostgreSQL backup to custom directory
python cli.py backup \
  --db-type postgres \
  --user postgres \
  --db-name testdb \
  --backup-dir /var/backups/postgres

# SQLite backup
python cli.py backup --db-type sqlite --db-name ./data/app.db
```

#### `restore` - Restore Database

```bash
python cli.py restore [OPTIONS]

Options:
  --backup-file PATH                          Backup file to restore (required)
  --db-type [mysql|postgres|sqlite|mongodb]   Database type (required)
  --host TEXT                                 Database host
  --port INTEGER                              Database port
  --user TEXT                                 Database username
  --password TEXT                             Database password (will prompt)
  --db-name TEXT                              Database name (required)
  --backup-dir TEXT                           Backup directory for metadata
  --skip-verification                         Skip integrity check (dangerous)
  --tables TEXT                               Comma-separated table list
  --help                                      Show help message
```

**Examples:**

```bash
# Full restore
python cli.py restore \
  --backup-file ./backups/20260413_120000.sql \
  --db-type mysql \
  --user root \
  --db-name mydb

# Restore specific tables
python cli.py restore \
  --backup-file ./backups/20260413_120000.sql \
  --db-type mysql \
  --user root \
  --db-name mydb \
  --tables users,orders,products

# Emergency restore (skip verification)
python cli.py restore \
  --backup-file ./backups/20260413_120000.dump \
  --db-type postgres \
  --user postgres \
  --db-name mydb \
  --skip-verification
```

#### `list-backups` - List Available Backups

```bash
python cli.py list-backups [OPTIONS]

Options:
  --db-type [mysql|postgres|sqlite|mongodb]  Database type (required)
  --backup-dir TEXT                          Backup directory (default: ./backups)
  --format [table|json]                      Output format (default: table)
  --help                                     Show help message
```

**Examples:**

```bash
# List all MySQL backups
python cli.py list-backups --db-type mysql

# Output as JSON
python cli.py list-backups --db-type postgres --format json
```

#### `verify` - Verify Backup Integrity

```bash
python cli.py verify [OPTIONS]

Options:
  --backup-file PATH                          Backup file to verify (required)
  --db-type [mysql|postgres|sqlite|mongodb]   Database type (required)
  --backup-dir TEXT                           Backup directory for metadata
  --help                                      Show help message
```

**Example:**

```bash
python cli.py verify \
  --backup-file ./backups/20260413_120000.sql \
  --db-type mysql
```

#### `restore-point-in-time` - Point-in-Time Recovery

```bash
python cli.py restore-point-in-time [OPTIONS]

Options:
  --target-time TEXT                          Target timestamp (YYYY-MM-DD HH:MM:SS)
  --db-type [mysql|postgres|sqlite|mongodb]   Database type (required)
  --host TEXT                                 Database host
  --port INTEGER                              Database port
  --user TEXT                                 Database username
  --password TEXT                             Database password
  --db-name TEXT                              Database name (required)
  --backup-dir TEXT                           Backup directory
  --help                                      Show help message
```

**Example:**

```bash
python cli.py restore-point-in-time \
  --target-time "2026-04-13 08:00:00" \
  --db-type mysql \
  --user root \
  --db-name mydb
```

### Python API

For programmatic access, use the Python API directly:

```python
from pathlib import Path
from core.backup import BackupManager
from core.restore import RestoreManager
from handlers import DatabaseConfig

# Configure database
config = DatabaseConfig(
    db_type='mysql',
    host='localhost',
    port=3306,
    user='root',
    password='password',
    db_name='mydb'
)

# Create backup
backup_mgr = BackupManager(config, './backups')
backup_file = backup_mgr.create_backup(backup_type='full', compress=True)
print(f"Backup created: {backup_file}")

# List backups
backups = backup_mgr.list_backups()
for backup in backups:
    print(f"{backup['timestamp']} - {backup['type']} - {backup['file']}")

# Restore backup
restore_mgr = RestoreManager(config, './backups')
restore_mgr.restore_full(backup_file)
print("Restore completed")

# Selective restore
restore_mgr.restore_specific(backup_file, ['users', 'orders'])

# Point-in-time restore
from datetime import datetime
target_time = datetime(2026, 4, 13, 8, 0, 0)
restore_mgr.restore_point_in_time(target_time)
```

## ⚙️ Configuration

### Environment Variables

```bash
# Database credentials (alternative to CLI flags)
export DB_HOST=localhost
export DB_PORT=3306
export DB_USER=root
export DB_PASSWORD=secret
export DB_NAME=production

# Backup settings
export BACKUP_DIR=/var/backups
export BACKUP_COMPRESS=true
```

### Configuration File

Create `config.json`:

```json
{
  "mysql": {
    "host": "localhost",
    "port": 3306,
    "user": "backup_user",
    "backup_dir": "/var/backups/mysql"
  },
  "postgres": {
    "host": "localhost",
    "port": 5432,
    "user": "postgres",
    "backup_dir": "/var/backups/postgres"
  }
}
```

## 🗄️ Database-Specific Notes

### MySQL

**File Format:** `.sql` (uncompressed) or `.sql.gz` (compressed)

**Features:**
- Single-transaction backups for InnoDB tables
- Includes routines, triggers, and stored procedures
- Streaming compression support

**Requirements:**
- `mysqldump` and `mysql` client tools installed
- User needs `SELECT`, `LOCK TABLES`, `SHOW VIEW` privileges

**Incremental Backups:**
Requires binary logging. Enable in `my.cnf`:
```ini
[mysqld]
log-bin=mysql-bin
server-id=1
binlog_format=ROW
```

### PostgreSQL

**File Format:** `.dump` (custom format with compression) or `.dump.gz` (additional gzip)

**Features:**
- Custom format for selective restore
- Built-in compression (level 9)
- BLOB support
- Parallel dump/restore (future feature)

**Requirements:**
- `pg_dump` and `pg_restore` version 12+
- User needs `pg_dump` privileges

**Incremental Backups:**
Requires WAL archiving. Configure in `postgresql.conf`:
```ini
wal_level = replica
archive_mode = on
archive_command = 'cp %p /var/lib/postgresql/wal_archive/%f'
```

### SQLite

**File Format:** `.db` (database file copy)

**Features:**
- Atomic file-based backup
- WAL mode for consistency
- No server required

**Requirements:**
- SQLite 3.x (included in Python)
- Write access to database file

**Limitations:**
- Incremental backups not supported
- Database must be on local filesystem

### MongoDB

**File Format:** Directory with BSON files

**Features:**
- Collection-level backup
- Oplog for point-in-time recovery
- JSON/BSON format options

**Requirements:**
- `mongodump` and `mongorestore` tools
- User needs `backup` and `restore` roles

**Incremental Backups:**
Requires replica set with oplog.

## 🏗️ Architecture

### Project Structure

```
database-backup-tool/
├── src/
│   ├── __init__.py
│   ├── handlers/              # Database-specific handlers
│   │   ├── __init__.py
│   │   ├── base.py           # Base handler interface
│   │   ├── mysql.py          # MySQL implementation
│   │   ├── postgres.py       # PostgreSQL implementation
│   │   ├── sqlite.py         # SQLite implementation
│   │   └── mongodb.py        # MongoDB implementation
│   ├── core/                  # Core business logic
│   │   ├── __init__.py
│   │   ├── backup.py         # Backup orchestration
│   │   ├── restore.py        # Restore orchestration
│   │   └── security.py       # Security utilities
│   └── utils/                 # Utilities
│       ├── __init__.py
│       ├── logging.py        # Logging configuration
│       └── validation.py     # Input validation
├── tests/                     # Test suite
│   ├── test_logging.py
│   ├── test_validation.py
│   ├── test_security.py
│   └── test_handlers/
├── examples/                  # Usage examples
│   ├── basic_backups.py
│   └── restore_example.py
├── docs/                      # Documentation
│   ├── installation.md
│   ├── usage.md
│   ├── security.md
│   └── api.md
├── cli.py                     # CLI entry point
├── requirements.txt
├── setup.py
├── README.md
└── LICENSE
```

### Design Principles

1. **Separation of Concerns**: Handlers execute, managers orchestrate
2. **Security First**: All inputs validated, paths sanitized
3. **Database Agnostic**: Common interface, database-specific implementations
4. **Fail-Safe**: Integrity checks, atomic operations, cleanup on failure
5. **Extensible**: Easy to add new database types

### Component Responsibilities

| Component | Responsibility |
|-----------|----------------|
| **BackupManager** | Orchestrates backup workflow, manages metadata |
| **RestoreManager** | Orchestrates restore workflow, verifies integrity |
| **Handlers** | Execute database-specific backup/restore commands |
| **Security** | Path validation, input sanitization |
| **Validation** | Input validation, type checking |
| **Logging** | Audit trail, error tracking |

## 🧪 Testing

### Run All Tests

```bash
# Run all tests
python -m unittest discover tests/ -v

# Run with coverage
pip install coverage
coverage run -m unittest discover tests/
coverage report
coverage html  # Generate HTML report
```

### Run Specific Tests

```bash
# Security tests
python -m unittest tests.test_security -v

# Logging tests
python -m unittest tests.test_logging -v

# Validation tests
python -m unittest tests.test_validation -v
```

### Integration Tests

```bash
# Test MySQL backup/restore cycle
python tests/restore_tests.py mysql

# Test PostgreSQL
python tests/restore_tests.py postgres

# Test SQLite
python tests/restore_tests.py sqlite

# Test MongoDB
python tests/restore_tests.py mongodb
```

## 🔐 Security Considerations

### Best Practices

1. **Never store passwords in plain text**
   - Use password prompting
   - Use environment variables
   - Use secure credential managers

2. **Restrict file permissions**
   - Backup directory: `0o700` (owner only)
   - Backup files: `0o600` (owner read/write)

3. **Verify backups regularly**
   ```bash
   python cli.py verify --backup-file <file> --db-type <type>
   ```

4. **Encrypt sensitive backups**
   ```bash
   # Encrypt after backup
   gpg --encrypt --recipient user@example.com backup.sql
   
   # Decrypt before restore
   gpg --decrypt backup.sql.gpg > backup.sql
   ```

5. **Test restore procedures**
   - Regular restore drills
   - Separate test environment
   - Document recovery procedures

### Security Features

- ✅ Path traversal prevention
- ✅ SQL injection protection
- ✅ Input sanitization
- ✅ Secure file permissions
- ✅ Integrity verification (SHA-256)
- ✅ Audit logging
- ✅ Connection encryption (SSL/TLS)

### Known Limitations

- Passwords may appear in process list during execution
- Binary logs require additional storage (MySQL)
- WAL archiving requires disk space (PostgreSQL)
- Large database backups may take significant time

## 🔧 Troubleshooting

### Common Issues

#### Permission Denied

```bash
Error: Permission denied: './backups'
```

**Solution:**
```bash
mkdir -p ./backups
chmod 700 ./backups
```

#### Connection Refused

```bash
Error: Connection refused
```

**Solutions:**
- Verify database is running: `systemctl status mysql`
- Check host/port: `telnet localhost 3306`
- Verify credentials
- Check firewall rules

#### Backup File Empty

```bash
Error: Backup file is empty
```

**Solutions:**
- Check disk space: `df -h`
- Verify database permissions
- Check error logs
- Test database connection

#### Compression Issues

```bash
Error: gzip: invalid compressed data
```

**Solutions:**
- Verify file is not corrupted: `gzip -t backup.sql.gz`
- Try uncompressed backup
- Check disk space during backup

### Debug Mode

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Or via CLI:
```bash
export LOG_LEVEL=DEBUG
python cli.py backup --db-type mysql --db-name mydb
```

### Getting Help

1. Check the [documentation](docs/)
2. Search [existing issues](https://github.com/RhooneN/db-cli/issues)
3. Create a new issue with:
   - Database type and version
   - Operating system
   - Full error message
   - Steps to reproduce

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup

```bash
# Clone repository
git clone https://github.com/yourusername/database-backup-tool.git
cd database-backup-tool

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
python -m unittest discover tests/ -v

# Run linters
flake8 src/ tests/
black src/ tests/
mypy src/
```

### Adding a New Database Handler

1. Create handler in `src/handlers/your_db.py`
2. Inherit from `BaseHandler`
3. Implement required methods
4. Add to `handlers/__init__.py`
5. Add tests
6. Update documentation

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Database client tools: MySQL, PostgreSQL, MongoDB teams
- Python packages: Click, psycopg2, pymongo, mysql-connector-python
- Contributors and testers

## 📞 Support

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/RhooneN/db-cli/issues)
- **Email**: cyamezdesokke@gmail.com

## 🗺️ Roadmap

- [ ] Parallel backup/restore
- [ ] Cloud storage integration (S3, Azure, GCS)
- [ ] Web UI dashboard
- [ ] Scheduled backups (cron integration)
- [ ] Email notifications
- [ ] Backup rotation policies
- [ ] Multi-database backup orchestration
- [ ] Backup encryption at rest
- [ ] Backup streaming to remote storage

---

**Made with ❤️ for database reliability**

