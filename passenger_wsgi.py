#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

user_site = os.path.expanduser('~/.local/lib/python3.6/site-packages')
if os.path.exists(user_site):
    sys.path.insert(0, user_site)

os.environ['FLASK_ENV'] = 'production'

try:
    from main import app
    
    application = app
        
    print("✓ Flask application loaded successfully with Python 3.6")
    
    if __name__ == '__main__':
        application.run(host='0.0.0.0', port=8000, debug=True)
        
except Exception as e:
    import logging
    logging.basicConfig(level=logging.DEBUG)
    logging.error(f"Error loading application: {e}")
    print(f"✗ Error loading application: {e}")
    raise
