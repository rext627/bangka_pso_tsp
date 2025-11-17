#!/usr/bin/env python3
import os
import sys

print("=== CONFIGURATION CHECK ===")
print(f"Current directory: {os.getcwd()}")
print(f"Python version: {sys.version}")
print(f"Python executable: {sys.executable}")

# Check if passenger_wsgi.py exists
if os.path.exists('passenger_wsgi.py'):
    print("✓ passenger_wsgi.py exists")
else:
    print("✗ passenger_wsgi.py not found")

# Check if main.py exists
if os.path.exists('main.py'):
    print("✓ main.py exists")
else:
    print("✗ main.py not found")

# Check if app directory exists
if os.path.exists('app'):
    print("✓ app directory exists")
else:
    print("✗ app directory not found")

# Check if templates exist
if os.path.exists('app/templates'):
    print("✓ app/templates exists")
else:
    print("✗ app/templates not found")

if os.path.exists('app/templates/index.html'):
    print("✓ app/templates/index.html exists")
else:
    print("✗ app/templates/index.html not found")

# Check static files
if os.path.exists('app/static'):
    print("✓ app/static exists")
else:
    print("✗ app/static not found")

print("\n=== ENVIRONMENT VARIABLES ===")
print(f"FLASK_ENV: {os.environ.get('FLASK_ENV', 'Not set')}")
print(f"FLASK_DEBUG: {os.environ.get('FLASK_DEBUG', 'Not set')}")

print("\n=== PYTHON PATH ===")
for path in sys.path:
    print(f"  {path}")

print("\n=== TESTING APP IMPORT ===")
try:
    from main import app
    print("✓ Successfully imported app from main.py")
    
    # Test routes
    print(f"✓ App has {len(app.url_map._rules)} routes:")
    for rule in app.url_map._rules:
        print(f"  - {rule.rule} -> {rule.endpoint}")
        
except Exception as e:
    print(f"✗ Error importing app: {e}")
