#!/usr/bin/env python3
"""
Quick Start Script for Food Waste Management System
Run this script to start the Flask web application
"""

import os
import webbrowser
from threading import Timer
from app import app, create_tables

def open_browser():
    """Open the web browser to the application URL"""
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == "__main__":
    print("🌱 Starting Food Waste Management System...")
    print("=" * 50)
    
    # Initialize the system
    create_tables()
    
    print("✅ Database initialized")
    print("✅ Blockchain initialized")
    print("✅ ML recipe recommender ready")
    
    # Check for API key
    if os.environ.get('SPOONACULAR_API_KEY'):
        print("✅ Spoonacular API key found - Enhanced recipes available!")
    else:
        print("⚠️  No Spoonacular API key - Using free TheMealDB API")
        print("   Set SPOONACULAR_API_KEY environment variable for enhanced features")
    
    print()
    print("🚀 Starting web server...")
    print("📱 Application will be available at: http://127.0.0.1:5000")
    print()
    print("💡 Quick Guide:")
    print("   1. Register a new account")
    print("   2. Choose your initial role (Donor, Recipient, or Home User)")
    print("   3. Switch between roles anytime using the dropdown in navigation")
    print("   4. Experience all perspectives of food waste management!")
    print()
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Open browser after 2 seconds
    Timer(2.0, open_browser).start()
    
    # Start the Flask application
    try:
        app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n✅ Server stopped successfully!")
        print("Thank you for using Food Waste Management System! 🌱")