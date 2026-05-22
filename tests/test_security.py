# tests/test_security.py
import unittest
import tempfile
import os
from pathlib import Path

from core.security import (
    validate_path,
    sanitize_input,
    SecurityError
)


class TestSecurity(unittest.TestCase):
    """Test security functions"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.cwd = os.getcwd()
        os.chdir(self.temp_dir)
    
    def tearDown(self):
        """Clean up after tests"""
        os.chdir(self.cwd)
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_validate_path_valid_file(self):
        """Test path validation with valid file in current directory"""
        test_file = Path(self.temp_dir) / "test.txt"
        test_file.touch()
        
        # Should not raise exception
        validate_path(test_file)
    
    def test_validate_path_valid_subdirectory(self):
        """Test path validation with valid subdirectory"""
        test_dir = Path(self.temp_dir) / "subdir"
        test_dir.mkdir()
        
        # Should not raise exception
        validate_path(test_dir)
    
    def test_validate_path_traversal_attack(self):
        """Test that path traversal is detected"""
        malicious_path = Path(self.temp_dir).parent / "malicious.txt"
        
        with self.assertRaises(SecurityError) as context:
            validate_path(malicious_path)
        
        self.assertIn("Path traversal", str(context.exception))
    
    def test_validate_path_dangerous_extension_exe(self):
        """Test that executable extensions are rejected"""
        dangerous_file = Path(self.temp_dir) / "malware.exe"
        
        with self.assertRaises(SecurityError) as context:
            validate_path(dangerous_file)
        
        self.assertIn("Invalid file extension", str(context.exception))
    
    def test_validate_path_dangerous_extension_dll(self):
        """Test that .dll extensions are rejected"""
        dangerous_file = Path(self.temp_dir) / "library.dll"
        
        with self.assertRaises(SecurityError):
            validate_path(dangerous_file)
    
    def test_validate_path_dangerous_extension_sh(self):
        """Test that .sh extensions are rejected"""
        dangerous_file = Path(self.temp_dir) / "script.sh"
        
        with self.assertRaises(SecurityError):
            validate_path(dangerous_file)
    
    def test_validate_path_dangerous_extension_bat(self):
        """Test that .bat extensions are rejected"""
        dangerous_file = Path(self.temp_dir) / "script.bat"
        
        with self.assertRaises(SecurityError):
            validate_path(dangerous_file)
    
 
    
    def test_validate_path_permissions_too_open(self):
        """Test that files with too open permissions are rejected"""
        test_file = Path(self.temp_dir) / "open_file.txt"
        test_file.touch()
        
        # Set permissions to 0o777 (too open)
        os.chmod(test_file, 0o777)
        
        with self.assertRaises(SecurityError) as context:
            validate_path(test_file)
        
        self.assertIn("Unsafe file permissions", str(context.exception))
    
    def test_validate_path_permissions_secure(self):
        """Test that files with secure permissions pass validation"""
        test_file = Path(self.temp_dir) / "secure_file.txt"
        test_file.touch()
        
        # Set permissions to 0o600 (owner read/write only)
        os.chmod(test_file, 0o600)
        
        # Should not raise exception
        validate_path(test_file)
    
    def test_sanitize_input_sql_injection(self):
        """Test sanitization removes SQL injection patterns"""
        malicious = "'; DROP TABLE users; --"
        sanitized = sanitize_input(malicious)
        
        self.assertNotIn(';', sanitized)
        self.assertNotIn('--', sanitized)
    
    def test_sanitize_input_comment_blocks(self):
        """Test sanitization removes comment blocks"""
        malicious = "test /* comment */ data"
        sanitized = sanitize_input(malicious)
        
        self.assertNotIn('/*', sanitized)
        self.assertNotIn('*/', sanitized)
    
    def test_sanitize_input_stored_procedures(self):
        """Test sanitization removes stored procedure patterns"""
        malicious = "EXEC xp_cmdshell 'dir'"
        sanitized = sanitize_input(malicious)
        
        self.assertNotIn('xp_', sanitized)
    
    def test_sanitize_input_shell_commands(self):
        """Test sanitization removes shell command patterns"""
        malicious = "file.txt; rm -rf /"
        sanitized = sanitize_input(malicious)
        
        self.assertNotIn(';', sanitized)
    
    def test_sanitize_input_path_traversal(self):
        """Test sanitization removes path traversal patterns"""
        malicious = "../../etc/passwd"
        sanitized = sanitize_input(malicious)
        
        self.assertNotIn('\\', sanitized)
    
    def test_sanitize_input_variable_substitution(self):
        """Test sanitization removes variable substitution patterns"""
        malicious = "test $variable data"
        sanitized = sanitize_input(malicious)
        
        self.assertNotIn('$', sanitized)
    
    def test_sanitize_input_clean_string(self):
        """Test that clean input is unchanged"""
        clean = "users_table_2024"
        sanitized = sanitize_input(clean)
        
        self.assertEqual(clean, sanitized)
    
    def test_sanitize_input_alphanumeric_underscore(self):
        """Test that alphanumeric with underscores passes through"""
        clean = "backup_db_name_123"
        sanitized = sanitize_input(clean)
        
        self.assertEqual(clean, sanitized)
    
    def test_sanitize_input_empty_string(self):
        """Test sanitization of empty string"""
        sanitized = sanitize_input('')
        self.assertEqual(sanitized, '')
    
    def test_sanitize_input_multiple_dangerous_chars(self):
        """Test sanitization removes multiple dangerous character types"""
        malicious = "test'; DROP TABLE users; -- xp_cmdshell $var /* comment */"
        sanitized = sanitize_input(malicious)
        
        # All dangerous patterns should be removed
        dangerous_patterns = [';', '--', '/*', '*/', 'xp_', '$', '\\']
        for pattern in dangerous_patterns:
            self.assertNotIn(pattern, sanitized)
            
if __name__ == '__main__':
    unittest.main()
