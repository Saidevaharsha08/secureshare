import sys
import os

# Add project root directory to path for Vercel serverless environment
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

# Expose WSGI handler for Vercel Serverless Function
app_handler = app
