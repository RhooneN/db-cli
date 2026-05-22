from .mysql import MySQLHandler
from .postgres import PostgresHandler
from .sqlite import SQLiteHandler
from .mongodb import MongoDBHandler

def get_handler(config):
    """Factory function to get appropriate database handler"""
    handlers = {
        'mysql': MySQLHandler,
        'postgres': PostgresHandler,
        'sqlite': SQLiteHandler,
        'mongodb': MongoDBHandler
    }
    
    handler_class = handlers.get(config.db_type.lower())
    if not handler_class:
        raise ValueError(f"Unsupported database type: {config.db_type}")
        
    return handler_class(config)

class DatabaseConfig:
    """Simple configuration class for database connections"""
    def __init__(self, db_type, host, port, user, password, db_name):
        self.db_type = db_type
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.db_name = db_name
