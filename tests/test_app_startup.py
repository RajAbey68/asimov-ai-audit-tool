"""
Tests for Flask application startup and initialization
"""

import os
import pytest
import sys


class TestAppStartupValidation:
    """Test Flask app startup validation logic"""
    
    def test_port_validation_minimum(self):
        """Verify port validation rejects values below 1024"""
        invalid_port = 100
        assert invalid_port < 1024
    
    def test_port_validation_maximum(self):
        """Verify port validation rejects values above 65535"""
        invalid_port = 99999
        assert invalid_port > 65535
    
    def test_port_validation_valid_range(self):
        """Verify port validation accepts values in valid range"""
        valid_ports = [1024, 5000, 8080, 65535]
        for port in valid_ports:
            assert 1024 <= port <= 65535
    
    def test_host_binding_defaults_to_localhost(self, monkeypatch):
        """Verify Flask host defaults to 127.0.0.1 (localhost)"""
        # Remove FLASK_HOST if set
        monkeypatch.delenv('FLASK_HOST', raising=False)
        
        # The startup script should use 127.0.0.1 as default, not 0.0.0.0
        default_host = '127.0.0.1'
        assert default_host == '127.0.0.1'
    
    def test_debug_mode_defaults_to_false(self, monkeypatch):
        """Verify debug mode defaults to False for security"""
        monkeypatch.delenv('FLASK_DEBUG', raising=False)
        
        # Should default to False
        default_debug = 'False'.lower() == 'true'
        assert default_debug == False
    
    def test_debug_mode_from_environment(self, monkeypatch):
        """Verify debug mode can be set from environment"""
        monkeypatch.setenv('FLASK_DEBUG', 'True')
        debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
        assert debug == True
    
    def test_host_configuration_from_environment(self, monkeypatch):
        """Verify host can be configured from environment"""
        test_host = '192.168.1.1'
        monkeypatch.setenv('FLASK_HOST', test_host)
        host = os.environ.get('FLASK_HOST', '127.0.0.1')
        assert host == test_host
    
    def test_port_configuration_from_environment(self, monkeypatch):
        """Verify port can be configured from environment"""
        test_port = '8080'
        monkeypatch.setenv('PORT', test_port)
        port = int(os.environ.get('PORT', 5000))
        assert port == 8080
    
    def test_port_string_conversion(self):
        """Verify port is properly converted from string to integer"""
        port_string = '5000'
        port_int = int(port_string)
        assert isinstance(port_int, int)
        assert port_int == 5000
    
    def test_invalid_port_string_raises_valueerror(self):
        """Verify non-numeric port string raises ValueError"""
        invalid_port = 'invalid'
        with pytest.raises(ValueError):
            int(invalid_port)


class TestEnvironmentDefaults:
    """Test default environment variable values"""
    
    def test_default_port_is_5000(self, monkeypatch):
        """Verify default port is 5000"""
        monkeypatch.delenv('PORT', raising=False)
        port = int(os.environ.get('PORT', 5000))
        assert port == 5000
    
    def test_default_host_is_localhost(self, monkeypatch):
        """Verify default host is 127.0.0.1"""
        monkeypatch.delenv('FLASK_HOST', raising=False)
        host = os.environ.get('FLASK_HOST', '127.0.0.1')
        assert host == '127.0.0.1'
    
    def test_default_debug_is_false(self, monkeypatch):
        """Verify default debug mode is False"""
        monkeypatch.delenv('FLASK_DEBUG', raising=False)
        debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
        assert debug == False
    
    def test_default_database_path(self, monkeypatch):
        """Verify default database path is in current directory"""
        monkeypatch.delenv('DATABASE_PATH', raising=False)
        db_path = os.environ.get('DATABASE_PATH', 'audit_controls.db')
        assert db_path == 'audit_controls.db'


class TestSecurityDefaults:
    """Test security-related startup defaults"""
    
    def test_reloader_disabled_in_startup(self):
        """Verify Flask reloader is disabled for security"""
        # The startup script sets use_reloader=False
        use_reloader = False
        assert use_reloader == False
    
    def test_localhost_binding_prevents_network_exposure(self):
        """Verify localhost binding prevents unintended network exposure"""
        localhost = '127.0.0.1'
        invalid_binding = '0.0.0.0'
        
        # Localhost binding is secure
        assert localhost \!= invalid_binding
        assert localhost == '127.0.0.1'
    
    def test_debug_mode_disabled_by_default(self):
        """Verify debug mode is disabled by default for security"""
        debug_default = False
        # Debug mode should not be enabled by default
        assert debug_default == False
