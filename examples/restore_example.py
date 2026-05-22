# examples/restore_example.py
from pathlib import Path
from datetime import datetime
from core.backup import BackupManager
from core.restore import RestoreManager

class DatabaseConfig:
    """Simple configuration class for database connections"""
    def __init__(self, db_type, host, port, user, password, db_name):
        self.db_type = db_type
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.db_name = db_name


print("******************************MYSQL*******************************************************")
print("******************************MYSQL*******************************************************")

def test_mysql_full_restore():
    """Test full restore with real verification"""
    import mysql.connector

    print("\n=== Full Database Restore Test ===")
    
    config = DatabaseConfig(
        db_type='mysql',
        host='localhost',
        port=3306,
        user='rhoone',
        password='abcd1234@',
        db_name='rhoonedb'
    )
    
    backup_dir = './backups/mysql'
    
    backup_mgr = BackupManager(config, backup_dir)
    restore_mgr = RestoreManager(config, backup_dir)

    try:
        # 🔌 Connect to DB
        conn = mysql.connector.connect(
            host=config.host,
            user=config.user,
            password=config.password,
            database=config.db_name
        ) 
        cursor = conn.cursor()

        # 🔍 1. Show current data
        print("\n--- BEFORE DELETE ---")
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(rows)

        # 💀 2. Delete everything
        print("\n--- DELETING DATA ---")
        cursor.execute("DELETE FROM test_users")
        conn.commit()

        # 🔍 3. Verify deletion
        print("\n--- AFTER DELETE ---")
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(rows)  # should be []
        cursor.close()
        conn.close()
        conn = mysql.connector.connect(
            host=config.host,
            user=config.user,
            password=config.password,
            database=config.db_name
        )
        cursor = conn.cursor()

        # 📦 4. Find backup
        backup_path = backup_mgr.get_last_full_backup()
        if backup_path is None:
            print("✗ No backups found")
            return
        
        print(f"\nFound backup: {backup_path}")

        # ♻️ 5. Restore
        print("\n--- RESTORING ---")
        restore_mgr.restore_full(backup_path)

        # 🔍 6. Verify restore
        print("\n--- AFTER RESTORE ---")
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(rows)

        print("\n✓ Restore test completed")

    except Exception as e:
        print(f"✗ Restore failed: {e}")


def example_list_backups():
    """Example: List all available backups"""
    print("\n=== List Available Backups Example ===")
    
    config = DatabaseConfig(
        db_type='mysql',
        host='localhost',
        port=3306,
        user='rhoone',
        password='abcd1234@',
        db_name='rhoonedb'
    )
    
    backup_dir = './backups/mysql'
    restore_mgr = RestoreManager(config, backup_dir)
    
    try:
        backups = restore_mgr.list_available_backups()
        
        if not backups:
            print("No backups found")
            return
        
        print(f"Found {len(backups)} backup(s):")
        for backup in backups:
            print(f"  - {backup['timestamp']}")
            print(f"    Type: {backup['type']}")
            print(f"    File: {backup['file']}")
            print()
        
    except Exception as e:
        print(f"✗ Failed to list backups: {e}")


def test_postgres_full_restore():
    """Test full restore with real verification - PostgreSQL"""
    import psycopg2
    print("\n=== PostgreSQL Full Database Restore Test ===")
    
    config = DatabaseConfig(
        db_type='postgres',
        host='localhost',
        port=5432,
        user='rhoone',
        password='abcd1234@',
        db_name='rhoonedb'
    )
    
    backup_dir = './backups/postgres'
    
    backup_mgr = BackupManager(config, backup_dir)
    restore_mgr = RestoreManager(config, backup_dir)
    
    try:
        # 🔌 Connect to DB
        conn = psycopg2.connect(
            host=config.host,
            port=config.port,
            user=config.user,
            password=config.password,
            database=config.db_name
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # 🔍 1. Show current data
        print("\n--- BEFORE DELETE ---")
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(f"Current rows: {rows}")
        
        # 💀 2. Delete everything
        print("\n--- DELETING DATA ---")
        cursor.execute("DELETE FROM test_users")
        print("Data deleted")
        
        # 🔍 3. Verify deletion
        print("\n--- AFTER DELETE ---")
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(f"Rows after delete: {rows}")  # should be []
        
        cursor.close()
        conn.close()
        
        # 📦 4. Find backup
        backup_path = backup_mgr.get_last_full_backup()
        if backup_path is None:
            print("✗ No backups found")
            return
        
        print(f"\nFound backup: {backup_path}")
        
        # ♻️ 5. Restore
        print("\n--- RESTORING ---")
        restore_mgr.restore_full(backup_path)
        
        # 🔍 6. Verify restore
        print("\n--- AFTER RESTORE ---")
        conn = psycopg2.connect(
            host=config.host,
            port=config.port,
            user=config.user,
            password=config.password,
            database=config.db_name
        )
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(f"Restored rows: {rows}")
        
        cursor.close()
        conn.close()
        
        print("\n✓ PostgreSQL restore test completed")
        
    except Exception as e:
        print(f"✗ Restore failed: {e}")
        import traceback
        traceback.print_exc()


def test_sqlite_full_restore():
    """Test full restore with real verification - SQLite"""
    import sqlite3
    print("\n=== SQLite Full Database Restore Test ===")
    
    db_file = './my_database.db'
    
    config = DatabaseConfig(
        db_type='sqlite',
        host=None,
        port=None,
        user=None,
        password=None,
        db_name="my_database.db"
    )
    
    backup_dir = './backups/sqlite'
    
    backup_mgr = BackupManager(config, backup_dir)
    restore_mgr = RestoreManager(config, backup_dir)
    
    try:
        # 🔌 Connect to DB
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        # 🔍 1. Show current data
        print("\n--- BEFORE DELETE ---")
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(f"Current rows: {rows}")
        
        # 💀 2. Delete everything
        print("\n--- DELETING DATA ---")
        cursor.execute("DELETE FROM test_users")
        conn.commit()
        print("Data deleted")
        
        # 🔍 3. Verify deletion
        print("\n--- AFTER DELETE ---")
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(f"Rows after delete: {rows}")  # should be []
        
        cursor.close()
        conn.close()
        
        # 📦 4. Find backup
        backup_path = backup_mgr.get_last_full_backup()
        if backup_path is None:
            print("✗ No backups found")
            return
        
        print(f"\nFound backup: {backup_path}")
        
        # ♻️ 5. Restore
        print("\n--- RESTORING ---")
        restore_mgr.restore_full(backup_path)
        
        # 🔍 6. Verify restore
        print("\n--- AFTER RESTORE ---")
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM test_users")
        rows = cursor.fetchall()
        print(f"Restored rows: {rows}")
        
        cursor.close()
        conn.close()
        
        print("\n✓ SQLite restore test completed")
        
    except Exception as e:
        print(f"✗ Restore failed: {e}")
        import traceback
        traceback.print_exc()


def test_mongodb_full_restore():
    """Test full restore with real verification - MongoDB"""
    from pymongo import MongoClient
    print("\n=== MongoDB Full Database Restore Test ===")
    
    config = DatabaseConfig(
        db_type='mongodb',
        host='localhost',
        port=27017,
        user='rhoone',
        password='abcd1234@',
        db_name='rhoonedb'
    )
    
    backup_dir = './backups/mongodb'
    
    backup_mgr = BackupManager(config, backup_dir)
    restore_mgr = RestoreManager(config, backup_dir)
    
    try:
        # 🔌 Connect to DB
        client = MongoClient(
            host=config.host,
            port=config.port,
            username=config.user,
            password=config.password
        )
        db = client[config.db_name]
        collection = db['test_users']
        
        # 🔍 1. Show current data
        print("\n--- BEFORE DELETE ---")
        docs = list(collection.find())
        print(f"Current documents: {len(docs)}")
        for doc in docs:
            print(f"  {doc}")
        
        # 💀 2. Delete everything
        print("\n--- DELETING DATA ---")
        result = collection.delete_many({})
        print(f"Deleted {result.deleted_count} documents")
        
        # 🔍 3. Verify deletion
        print("\n--- AFTER DELETE ---")
        docs = list(collection.find())
        print(f"Documents after delete: {len(docs)}")  # should be 0
        
        client.close()
        
        # 📦 4. Find backup
        backup_path = backup_mgr.get_last_full_backup()
        if backup_path is None:
            print("✗ No backups found")
            return
        
        print(f"\nFound backup: {backup_path}")
        
        # ♻️ 5. Restore
        print("\n--- RESTORING ---")
        restore_mgr.restore_full(backup_path)
        
        # 🔍 6. Verify restore
        print("\n--- AFTER RESTORE ---")
        client = MongoClient(
            host=config.host,
            port=config.port,
            username=config.user,
            password=config.password
        )
        db = client[config.db_name]
        collection = db['test_users']
        
        docs = list(collection.find())
        print(f"Restored documents: {len(docs)}")
        for doc in docs:
            print(f"  {doc}")
        
        client.close()
        
        print("\n✓ MongoDB restore test completed")
        
    except Exception as e:
        print(f"✗ Restore failed: {e}")
        import traceback
        traceback.print_exc()

def setup_test_data_mysql():
    import mysql.connector
    print("\n=== Setting up MYSQL test data ===")
    conn = mysql.connector.connect(
        host="localhost",
        user="rhoone",
        port=3306,
        password="abcd1234@",
        database="rhoonedb"
    )

    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS test_users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100),
        age INT
    )
    """)

    cur.execute(
        "INSERT INTO test_users (name, age) VALUES (%s, %s)",
        ("Alice", 25)
    )
    
    conn.commit()
    cur.execute("SELECT * FROM test_users")
    rows = cur.fetchall()
    print("test_users", rows)
    cur.execute("SELECT * FROM users")
    rows = cur.fetchall()
    print("users", rows)


    cur.close()
    conn.close()

def setup_test_data_postgres():
    """Helper: Create test data for PostgreSQL"""
    import psycopg2
    print("\n=== Setting up PostgreSQL test data ===")
    
    conn = psycopg2.connect(
        host='localhost',
        port=5432,
        user='rhoone',
        password='abcd1234@',
        database='rhoonedb'
    )
    conn.autocommit = True
    cursor = conn.cursor()
    
    # Create test table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS test_users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100),
            email VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Insert test data
    cursor.execute("DELETE FROM test_users")
    cursor.execute("""
        INSERT INTO test_users (name, email) VALUES
        ('Alice', 'alice@example.com'),
        ('Bob', 'bob@example.com'),
        ('Charlie', 'charlie@example.com')
    """)
    
    cursor.execute("SELECT COUNT(*) FROM test_users")
    count = cursor.fetchone()[0]
    print(f"Created {count} test users")
    
    cursor.close()
    conn.close()


def setup_test_data_sqlite():
    """Helper: Create test data for SQLite"""
    import sqlite3
    print("\n=== Setting up SQLite test data ===")
    
    conn = sqlite3.connect('./my_database.db')
    cursor = conn.cursor()
    
    # Create test table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS test_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Insert test data
    cursor.execute("DELETE FROM test_users")
    cursor.execute("""
        INSERT INTO test_users (name, email) VALUES
        ('Alice', 'alice@example.com'),
        ('Bob', 'bob@example.com'),
        ('Charlie', 'charlie@example.com')
    """)
    
    conn.commit()
    
    cursor.execute("SELECT COUNT(*) FROM test_users")
    count = cursor.fetchone()[0]
    print(f"Created {count} test users")
    
    cursor.close()
    conn.close()


def setup_test_data_mongodb():
    """Helper: Create test data for MongoDB"""
    from pymongo import MongoClient
    print("\n=== Setting up MongoDB test data ===")
    
    client = MongoClient(
        host='localhost',
        port=27017,
        username='rhoone',
        password='abcd1234@'
    )
    
    db = client['testdb']
    collection = db['test_users']
    
    # Clear and insert test data
    collection.delete_many({})
    collection.insert_many([
        {'name': 'Alice', 'email': 'alice@example.com'},
        {'name': 'Bob', 'email': 'bob@example.com'},
        {'name': 'Charlie', 'email': 'charlie@example.com'}
    ])
    
    count = collection.count_documents({})
    print(f"Created {count} test users")
    
    client.close()


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python restore_tests.py <database_type>")
        print("Options: postgres, sqlite, mongodb, mysql, All")
        sys.exit(1)
    
    db_type = sys.argv[1].lower()
    
    if db_type == 'postgres':
        # Setup and test
        setup_test_data_postgres()
        
        # Create a backup first
        print("\n=== Creating initial backup ===")
        config = DatabaseConfig(
            db_type='postgres',
            host='localhost',
            port=5432,
            user='rhoone',
            password='abcd1234@',
            db_name='rhoonedb'
        )
        backup_mgr = BackupManager(config, './backups/postgres')
        backup_file = backup_mgr.create_backup('full')
        print(f"Backup created: {backup_file}")
        
        # Run tests
        test_postgres_full_restore()
        
        
    elif db_type == 'mysql':
        # Setup and test
        setup_test_data_mysql()
        
        # Create a backup first
        print("\n=== Creating initial backup ===")
        config = DatabaseConfig(
            db_type='mysql',
            host='localhost',
            port=3306,
            user='rhoone',
            password='abcd1234@',
            db_name='rhoonedb'
        )
        backup_mgr = BackupManager(config, './backups/mysql')
        backup_file = backup_mgr.create_backup('full')
        print(f"Backup created: {backup_file}")
        
        # Run tests
        test_mysql_full_restore()
        
        
    elif db_type == 'sqlite':
        setup_test_data_sqlite()
        
        print("\n=== Creating initial backup ===")
        config = DatabaseConfig(
            db_type='sqlite',
            host=None,
            port=None,
            user=None,
            password=None,
            db_name='./my_database.db'
        )
        backup_mgr = BackupManager(config, './backups/sqlite')
        backup_file = backup_mgr.create_backup('full')
        print(f"Backup created: {backup_file}")
        
        test_sqlite_full_restore()
        
    elif db_type == 'mongodb':
        setup_test_data_mongodb()
        
        print("\n=== Creating initial backup ===")
        config = DatabaseConfig(
            db_type='mongodb',
            host='localhost',
            port=27017,
            user='rhoone',
            password='abcd1234@',
            db_name='testdb'
        )
        backup_mgr = BackupManager(config, './backups/mongodb')
        backup_file = backup_mgr.create_backup('full')
        print(f"Backup created: {backup_file}")
        
        test_mongodb_full_restore()
        
    else:
        print(f"Unknown database type: {db_type}")
        sys.exit(1)

