import os
import sqlite3
from app import app, db

def check_database():
    """Check if database has correct schema"""
    db_path = 'food_waste_management.db'
    
    if not os.path.exists(db_path):
        print("❌ Database does not exist")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if users table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        if not cursor.fetchone():
            print("❌ Users table does not exist")
            conn.close()
            return False
        
        # Check columns in users table
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"✓ Users table exists with columns: {column_names}")
        
        required_columns = ['id', 'name', 'email', 'password_hash', 'role', 'latitude', 'longitude', 'address']
        missing_columns = [col for col in required_columns if col not in column_names]
        
        if missing_columns:
            print(f"❌ Missing columns: {missing_columns}")
            conn.close()
            return False
        
        print("✓ All required columns present")
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Error checking database: {e}")
        return False

def recreate_database():
    """Delete and recreate database with correct schema"""
    db_path = 'food_waste_management.db'
    
    # Delete old database
    if os.path.exists(db_path):
        os.remove(db_path)
        print("✓ Deleted old database")
    
    # Create new database with correct schema
    with app.app_context():
        db.create_all()
        print("✓ Created new database with all tables")
        
        # Verify the schema
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        print(f"✓ Users table columns: {column_names}")
        conn.close()

if __name__ == '__main__':
    print("Checking database schema...")
    if not check_database():
        print("\nRecreating database...")
        recreate_database()
        print("\n✓ Database fixed successfully!")
    else:
        print("\n✓ Database is already correct!")
