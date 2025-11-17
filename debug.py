#!/usr/bin/env python3
"""
Debug script untuk cPanel deployment
Jalankan script ini untuk mengecek konfigurasi
"""

import sys
import os

print("=== DEBUG INFO ===")
print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")
print(f"Files in current directory: {os.listdir('.')}")

# Check if main.py exists
if os.path.exists('main.py'):
    print("✓ main.py found")
else:
    print("✗ main.py not found")

# Check if app folder exists
if os.path.exists('app'):
    print("✓ app folder found")
    print(f"App folder contents: {os.listdir('app')}")
else:
    print("✗ app folder not found")

# Check if requirements.txt exists
if os.path.exists('requirements.txt'):
    print("✓ requirements.txt found")
else:
    print("✗ requirements.txt not found")

# Try to import Flask
try:
    import flask
    print(f"✓ Flask version: {flask.__version__}")
except ImportError:
    print("✗ Flask not installed")

# Try to import the app
try:
    from main import app
    print("✓ App imported successfully")
    print(f"App name: {app.name}")
    print(f"App static folder: {app.static_folder}")
    print(f"App template folder: {app.template_folder}")
except Exception as e:
    print(f"✗ Error importing app: {e}")

print("=== END DEBUG ===")

