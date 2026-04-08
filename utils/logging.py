import logging
from functools import wraps
from typing import Callable

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('DatabaseBackup')

def audit_log(func: Callable) -> Callable:
    """Decorator to log security-relevant operations"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            logger.info(f"Starting {func.__name__} operation")
            result = func(*args, **kwargs)
            logger.info(f"Completed {func.__name__} operation successfully")
            return result
        except Exception as e:
            logger.error(f"Failed {func.__name__} operation: {e}")
            raise
    return wrapper

def custom_audit_log(func: Callable) -> Callable:
    @wraps(func)
    def wrapper(*args, **kwargs):
        a = 'azerty'
        b = 'querty'
        try:
            result = func(3, 15)
        except Exception as e:
            print(a, b)
        return wrapper
        