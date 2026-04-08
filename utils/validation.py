class ValidationError(Exception):
    """Custom exception for data validation errors"""
    pass

def validate_backup_type(backup_type: str) -> str:
    """Validate backup type"""
    valid_types = {'full', 'incremental', 'differential'}
    if backup_type.lower() not in valid_types:
        raise ValidationError(f"Invalid backup type. Must be one of: {valid_types}")
    return backup_type.lower()

def validate_config(config) -> None:
    """Validate database configuration"""
    if not config.db_type or not config.db_name:
        raise ValidationError("Database type and name are required")
        
    if config.db_type.lower() not in {'mysql', 'postgres', 'sqlite', 'mongodb'}:
        raise ValidationError("Unsupported database type")
        
    if config.db_type.lower() != 'sqlite':
        if not config.host or not config.user or not config.password:
            raise ValidationError("Host, user, and password are required for non-SQLite databases")
