"""
Create simple database without location fields
"""
import sqlite3
import os

# Create database
conn = sqlite3.connect('food_waste_management.db')
cursor = conn.cursor()

print("Creating simple database schema...")

# Create users table (without location fields)
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20)
)
''')
print("✓ Created users table")

# Create food_listings table (without location fields)
cursor.execute('''
CREATE TABLE IF NOT EXISTS food_listings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    quantity VARCHAR(50) NOT NULL,
    expiry_time VARCHAR(100) NOT NULL,
    location VARCHAR(200) NOT NULL,
    recipient_id INTEGER,
    status VARCHAR(20) DEFAULT 'Available',
    block_hash VARCHAR(64),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (donor_id) REFERENCES users(id),
    FOREIGN KEY (recipient_id) REFERENCES users(id)
)
''')
print("✓ Created food_listings table")

# Create blockchain table
cursor.execute('''
CREATE TABLE IF NOT EXISTS blockchain (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    "index" INTEGER NOT NULL,
    data TEXT NOT NULL,
    hash VARCHAR(64) NOT NULL,
    prev_hash VARCHAR(64) NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')
print("✓ Created blockchain table")

# Create recipes_cache table
cursor.execute('''
CREATE TABLE IF NOT EXISTS recipes_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ingredients_text TEXT NOT NULL,
    recipe_json TEXT NOT NULL,
    similarity_score FLOAT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')
print("✓ Created recipes_cache table")

conn.commit()

# Verify
cursor.execute("PRAGMA table_info(users)")
cols = [row[1] for row in cursor.fetchall()]
print(f"\n✓ Users columns: {cols}")

conn.close()

# Copy to instance folder
os.makedirs('instance', exist_ok=True)
import shutil
shutil.copy('food_waste_management.db', 'instance/food_waste_management.db')
print("✓ Copied to instance folder")

print("\n✅ Simple database ready!")
