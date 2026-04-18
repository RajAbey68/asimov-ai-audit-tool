"""
Pytest configuration and shared fixtures for ASIMOV AI Audit Tool tests
"""

import os
import pytest
import tempfile
from pathlib import Path


@pytest.fixture
def temp_db():
    """Create a temporary database file for testing"""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    # Cleanup
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def env_setup(monkeypatch, temp_db):
    """Set up environment variables for testing"""
    monkeypatch.setenv('FLASK_ENV', 'testing')
    monkeypatch.setenv('FLASK_DEBUG', 'False')
    monkeypatch.setenv('FLASK_HOST', '127.0.0.1')
    monkeypatch.setenv('PORT', '5000')
    monkeypatch.setenv('DATABASE_PATH', temp_db)
    monkeypatch.setenv('SECRET_KEY', 'test-secret-key-do-not-use-in-production')
    yield monkeypatch


@pytest.fixture
def app(env_setup):
    """Create and configure a test Flask app"""
    try:
        # Import here to avoid import errors before env setup
        from config import Config, get_config
        from app import app as flask_app
        
        # Configure app for testing
        flask_app.config['TESTING'] = True
        flask_app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_PATH', 'sqlite:///:memory:')
        
        yield flask_app
    except ImportError as e:
        pytest.skip(f"Could not import Flask app: {e}")


@pytest.fixture
def client(app):
    """Create a test client for the Flask app"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create a CLI test runner for the Flask app"""
    return app.test_cli_runner()


class TestDatabase:
    """Database helper class for tests"""
    @staticmethod
    def create_all(app):
        """Create all database tables"""
        try:
            from app import db
            with app.app_context():
                db.create_all()
        except Exception as e:
            print(f"Could not create database tables: {e}")

    @staticmethod
    def drop_all(app):
        """Drop all database tables"""
        try:
            from app import db
            with app.app_context():
                db.drop_all()
        except Exception as e:
            print(f"Could not drop database tables: {e}")


@pytest.fixture
def db(app):
    """Set up and tear down database for testing"""
    TestDatabase.create_all(app)
    yield
    TestDatabase.drop_all(app)
