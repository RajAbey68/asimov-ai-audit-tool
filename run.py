#!/usr/bin/env python3
"""
ASIMOV AI Governance Audit Tool - Deployment Script
This script runs the Flask application for deployment
"""

import os
import sys
from pathlib import Path

# Ensure the database is loaded before starting the app
try:
    # Configure database path from environment
    db_path = os.environ.get('DATABASE_PATH', 'audit_controls.db')

    # Check if database exists, if not create it
    if not os.path.exists(db_path):
        print("Initializing database...")
        import main
        print("Database initialized successfully")

    # Start the Flask application
    print("Starting ASIMOV AI Governance Audit Tool...")
    from app import app

    # Security: Get configuration from environment
    host = os.environ.get('FLASK_HOST', '127.0.0.1')  # Default to localhost, not 0.0.0.0
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'

    # Validate port is in valid range
    if port < 1024 or port > 65535:
        print(f"Error: Port {port} is out of valid range (1024-65535)")
        sys.exit(1)

    print(f"Starting server on {host}:{port}")

    # Run the application with security settings
    app.run(
        host=host,
        port=port,
        debug=debug,
        use_reloader=False  # Disable reloader in production
    )

except ValueError as e:
    print(f"Configuration error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"Error starting application: {e}")
    sys.exit(1)