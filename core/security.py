import hashlib
import hmac
import secrets
import os
from pathlib import Path
from typing import Optional
from utils.logging import logger

class SecurityConfig:
    strict_permissions = True
    
def is_strict():
    return SecurityConfig.strict_permissions
    
class SecurityError(Exception):
    """Custom exception for security-related errors"""
    pass

def validate_path(path: Path) -> None:
    """Validate path is safe and within allowed directories"""
    try:
        real_path = path.resolve()
        if not str(real_path).startswith(str(Path.cwd())):
            raise SecurityError("Path traversal detected")
        
        if path.suffix.lower() in {'.exe', '.dll', '.sh', '.bat'}:
            raise SecurityError("Invalid file extension")
        
        if path.exists():
            if is_strict():
                mode = os.stat(path).st_mode
                if mode & 0o777 != 0o600:
                    raise SecurityError("Unsafe file permissions")
            else:
                logger.warning("Unsafe file permissions (ignored)")
                            
    except Exception as e:
        logger.error(f"Path validation failed: {e}")
        raise

def sanitize_input(value: str) -> str:
    """Sanitize input to prevent injection attacks"""
    dangerous_chars = [';', '--', '/*', '*/', 'xp_', '$', '\\']
    sanitized = value
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '')
    return sanitized
