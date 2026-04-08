from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from contextlib import contextmanager

class BaseHandler(ABC):
    @abstractmethod
    def __init__(self, config):
        pass
        
    @abstractmethod
    def _test_connection(self):
        pass
        
    @contextmanager
    @abstractmethod
    def secure_connection(self):
        pass
        
    @abstractmethod
    def verify_backup_integrity(self, backup_path: Path, metadata) -> bool:
        pass
        
    @abstractmethod
    def restore_specific_objects(self, backup_path: Path, objects: List[str]) -> None:
        pass

