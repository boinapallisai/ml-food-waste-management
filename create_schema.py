"""
Direct SQL schema creation
Creates the database schema using raw SQL to ensure all columns are present
"""
import sqlite3
import os

# Remove old database
if os.path.exists('food_waste_management.db'):
    os.remove('food_waste_management.db')
    print("✓ Removed old database")

# Create new database and schema
conn = sqlite3.connect('food_waste_management.db')
cursor = conn.cursor()

print("Creating database schema...")

# Create users table
cursor.execute('''
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20),
    latitude FLOAT,
    longitude FLOAT,
    address VARCHAR(300)
)
''')
print("✓ Created users table")

# Create food_listings table
cursor.execute('''
CREATE TABLE food_listings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    quantity VARCHAR(50) NOT NULL,
    expiry_time VARCHAR(100) NOT NULL,
    location VARCHAR(200) NOT NULL,
    latitude FLOAT,
    longitude FLOAT,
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
CREATE TABLE blockchain (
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
CREATE TABLE recipes_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ingredients_text TEXT NOT NULL,
    recipe_json TEXT NOT NULL,
    similarity_score FLOAT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
''')
print("✓ Created recipes_cache table")

conn.commit()

# Verify schema
print("\nVerifying schema...")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print(f"✓ Tables created: {[t[0] for t in tables]}")

# Verify users table columns
cursor.execute("PRAGMA table_info(users)")
columns = cursor.fetchall()
print(f"\n✓ Users table columns:")
for col in columns:
    col_name = col[1]
    col_type = col[2]
    nullable = "NOT NULL" if col[3] else "NULL"
    print(f"  - {col_name} ({col_type}) {nullable}")

conn.close()

print("\n✅ Database created successfully!")
print("Run: python app.py")
