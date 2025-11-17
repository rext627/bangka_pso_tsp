#!/usr/bin/env python3
"""
Debug script untuk mencari penyebab error 500
"""

import sys
import os
import traceback

print("=== DEBUG ERROR 500 ===")

# Check Python path
print(f"Python executable: {sys.executable}")
print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")

# Add user site-packages to path
user_site = os.path.expanduser('~/.local/lib/python3.6/site-packages')
if os.path.exists(user_site):
    sys.path.insert(0, user_site)
    print(f"Added user site-packages: {user_site}")

# Check if files exist
files_to_check = [
    'main.py',
    'app/__init__.py',
    'app/routes.py',
    'src/data_loader.py',
    'src/pso_tsp.py',
    'src/visualize.py',
    'src/utils.py',
    'data/nodes.csv'
]

print("\n=== Checking files ===")
for file in files_to_check:
    if os.path.exists(file):
        print(f"✓ {file} exists")
    else:
        print(f"✗ {file} missing")

# Test imports one by one
print("\n=== Testing imports ===")

try:
    import flask
    print(f"✓ Flask: {flask.__version__}")
except Exception as e:
    print(f"✗ Flask import error: {e}")

try:
    import numpy
    print(f"✓ NumPy: {numpy.__version__}")
except Exception as e:
    print(f"✗ NumPy import error: {e}")

try:
    import pandas
    print(f"✓ Pandas: {pandas.__version__}")
except Exception as e:
    print(f"✗ Pandas import error: {e}")

try:
    import folium
    print(f"✓ Folium: {folium.__version__}")
except Exception as e:
    print(f"✗ Folium import error: {e}")

try:
    import pyswarms
    print(f"✓ PySwarms: {pyswarms.__version__}")
except Exception as e:
    print(f"✗ PySwarms import error: {e}")

# Test app imports
print("\n=== Testing app imports ===")

try:
    from app import create_app
    print("✓ app.create_app imported")
except Exception as e:
    print(f"✗ app.create_app import error: {e}")
    traceback.print_exc()

try:
    from main import app
    print("✓ main.app imported")
except Exception as e:
    print(f"✗ main.app import error: {e}")
    traceback.print_exc()

try:
    from passenger_wsgi import application
    print("✓ passenger_wsgi.application imported")
except Exception as e:
    print(f"✗ passenger_wsgi.application import error: {e}")
    traceback.print_exc()

print("\n=== END DEBUG ===")
