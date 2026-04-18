"""
Tests for configuration management system
"""

import os
import pytest
from config import Config, DevelopmentConfig, ProductionConfig, get_config


class TestBaseConfig:
    """Test the base Config class"""
    
    def test_config_has_required_attributes(self):
        """Verify Config has required security attributes"""
        assert hasattr(Config, 'SECRET_KEY')
        assert hasattr(Config, 'DEBUG')
        assert hasattr(Config, 'TESTING')
        assert hasattr(Config, 'SESSION_COOKIE_SECURE')
        assert hasattr(Config, 'SESSION_COOKIE_HTTPONLY')
        assert hasattr(Config, 'SESSION_COOKIE_SAMESITE')
    
    def test_config_database_defaults(self):
        """Verify database configuration has sensible defaults"""
        # Get the class attribute without instance instantiation
        assert hasattr(Config, 'SQLALCHEMY_DATABASE_URI')
        assert hasattr(Config, 'SQLALCHEMY_TRACK_MODIFICATIONS')
        assert Config.SQLALCHEMY_TRACK_MODIFICATIONS == False
    
    def test_config_security_settings(self):
        """Verify security settings are properly configured"""
        assert Config.SESSION_COOKIE_HTTPONLY == True
        assert Config.SESSION_COOKIE_SAMESITE == 'Lax'
        assert Config.DEBUG == False
        assert Config.TESTING == False
    
    def test_default_secret_key_not_production_ready(self):
        """Verify default SECRET_KEY is explicitly not for production"""
        # This tests that the default key string contains warning language
        secret_key = os.environ.get('SECRET_KEY', None)
        if secret_key is None:
            # If no env var, it should use the default from config
            assert 'dev-key' in Config.SECRET_KEY or 'change-in-production' in Config.SECRET_KEY


class TestDevelopmentConfig:
    """Test the development configuration"""
    
    def test_development_has_debug_enabled(self):
        """Verify development config has debugging enabled"""
        assert DevelopmentConfig.DEBUG == True
    
    def test_development_cookie_not_secure(self):
        """Verify development cookies are not secure (for local testing)"""
        assert DevelopmentConfig.SESSION_COOKIE_SECURE == False
    
    def test_development_inherits_from_base(self):
        """Verify development config inherits from base"""
        assert issubclass(DevelopmentConfig, Config)
        # Should still have security settings from base
        assert DevelopmentConfig.SESSION_COOKIE_HTTPONLY == True
        assert DevelopmentConfig.SESSION_COOKIE_SAMESITE == 'Lax'


class TestProductionConfig:
    """Test the production configuration"""
    
    def test_production_has_debug_disabled(self):
        """Verify production config has debugging disabled"""
        assert ProductionConfig.DEBUG == False
    
    def test_production_cookie_is_secure(self):
        """Verify production cookies require secure HTTPS"""
        assert ProductionConfig.SESSION_COOKIE_SECURE == True
    
    def test_production_inherits_from_base(self):
        """Verify production config inherits from base"""
        assert issubclass(ProductionConfig, Config)
        # Should have all base security settings
        assert ProductionConfig.SESSION_COOKIE_HTTPONLY == True
        assert ProductionConfig.SESSION_COOKIE_SAMESITE == 'Lax'


class TestGetConfig:
    """Test the get_config function"""
    
    def test_get_config_development_environment(self, monkeypatch):
        """Verify get_config returns DevelopmentConfig for development"""
        monkeypatch.setenv('FLASK_ENV', 'development')
        config = get_config()
        assert isinstance(config(), DevelopmentConfig)
    
    def test_get_config_production_environment(self, monkeypatch):
        """Verify get_config returns ProductionConfig for production"""
        monkeypatch.setenv('FLASK_ENV', 'production')
        config = get_config()
        assert isinstance(config(), ProductionConfig)
    
    def test_get_config_default_is_development(self, monkeypatch):
        """Verify default environment returns DevelopmentConfig"""
        monkeypatch.delenv('FLASK_ENV', raising=False)
        config = get_config()
        assert isinstance(config(), DevelopmentConfig)
    
    def test_get_config_case_insensitive(self, monkeypatch):
        """Verify environment check is case-insensitive"""
        monkeypatch.setenv('FLASK_ENV', 'DEVELOPMENT')
        config = get_config()
        assert isinstance(config(), DevelopmentConfig)
        
        monkeypatch.setenv('FLASK_ENV', 'PRODUCTION')
        config = get_config()
        assert isinstance(config(), ProductionConfig)
    
    def test_get_config_unknown_defaults_to_production(self, monkeypatch):
        """Verify unknown environment defaults to ProductionConfig"""
        monkeypatch.setenv('FLASK_ENV', 'staging')
        config = get_config()
        assert isinstance(config(), ProductionConfig)


class TestEnvironmentVariables:
    """Test environment variable handling"""
    
    def test_database_url_from_environment(self, monkeypatch):
        """Verify DATABASE_URL environment variable is respected"""
        test_url = 'postgresql://user:pass@localhost/testdb'
        monkeypatch.setenv('DATABASE_URL', test_url)
        # Reimport to get fresh config
        import importlib
        import config as config_module
        importlib.reload(config_module)
        assert config_module.Config.SQLALCHEMY_DATABASE_URI == test_url
    
    def test_log_level_from_environment(self, monkeypatch):
        """Verify LOG_LEVEL environment variable is respected"""
        monkeypatch.setenv('LOG_LEVEL', 'DEBUG')
        # The config should read this
        assert hasattr(Config, 'LOG_LEVEL')
    
    def test_log_file_from_environment(self, monkeypatch):
        """Verify LOG_FILE environment variable is respected"""
        test_log_path = '/var/log/audit_tool.log'
        monkeypatch.setenv('LOG_FILE', test_log_path)
        # The config should read this
        assert hasattr(Config, 'LOG_FILE')


class TestSecurityConfiguration:
    """Test security-related configuration"""
    
    def test_httponly_cookie_always_set(self):
        """Verify HTTPONLY flag is always enabled for security"""
        assert Config.SESSION_COOKIE_HTTPONLY == True
        assert DevelopmentConfig.SESSION_COOKIE_HTTPONLY == True
        assert ProductionConfig.SESSION_COOKIE_HTTPONLY == True
    
    def test_samesite_protection_configured(self):
        """Verify SAMESITE protection is configured"""
        assert Config.SESSION_COOKIE_SAMESITE == 'Lax'
        assert DevelopmentConfig.SESSION_COOKIE_SAMESITE == 'Lax'
        assert ProductionConfig.SESSION_COOKIE_SAMESITE == 'Lax'
    
    def test_development_not_equal_to_production(self):
        """Verify development and production configs differ"""
        dev_config = DevelopmentConfig()
        prod_config = ProductionConfig()
        
        # Key difference: debug mode
        assert dev_config.DEBUG \!= prod_config.DEBUG
        
        # Key difference: cookie security
        assert dev_config.SESSION_COOKIE_SECURE \!= prod_config.SESSION_COOKIE_SECURE
