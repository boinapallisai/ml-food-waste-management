"""
Database initialization script
This script properly creates all database tables with correct schema
"""
import os
import sys

# Remove any existing empty database
if os.path.exists('food_waste_management.db'):
    os.remove('food_waste_management.db')
    print("✓ Removed old database file")

# Import Flask app and models
from app import app
from models import db, User, FoodListing, BlockchainRecord, RecipeCache

print("✓ Imported models successfully")
print(f"  - User model with columns: id, name, email, password_hash, role, latitude, longitude, address")
print(f"  - FoodListing model")
print(f"  - BlockchainRecord model")
print(f"  - RecipeCache model")

# Create all tables within app context
with app.app_context():
    print("\nCreating database tables...")
    db.create_all()
    print("✓ Database tables created successfully")
    
    # Verify tables were created
    import sqlite3
    conn = sqlite3.connect('food_waste_management.db')
    cursor = conn.cursor()
    
    # Check all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"\n✓ Created tables: {[t[0] for t in tables]}")
    
    # Verify users table schema
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    print(f"\n✓ Users table schema:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    conn.close()

print("\n✅ Database initialization complete!")
print("You can now run: python app.py")
