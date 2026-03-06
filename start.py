"""
Simple startup script for Food Waste Management System
"""
import os
import webbrowser
import time
from threading import Timer

def open_browser():
    """Open browser after a short delay"""
    time.sleep(2)
    webbrowser.open('http://127.0.0.1:5000')

print("=" * 60)
print("  FOOD WASTE MANAGEMENT SYSTEM")
print("=" * 60)
print("\n✓ Google Gemini AI integrated")
print("✓ Blockchain tracking enabled")
print("✓ ML-based recommendations active")
print("\n🌐 Starting server at http://127.0.0.1:5000")
print("\nPress CTRL+C to stop the server")
print("=" * 60)
print()

# Open browser in background
Timer(2.0, open_browser).start()

# Start Flask app
from app import app, create_tables

# Ensure database exists
create_tables()

# Run the app
if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)
