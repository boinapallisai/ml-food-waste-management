"""
SQLite migration for dynamic role switching system
- Adds role_history table
- Adds enhanced role and NGO verification columns to users
- Adds role context columns to food_listings
Run: python migrate_role_system.py
"""
import sqlite3
import os

DB_PATH = os.environ.get(
    'DATABASE_PATH',
    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'food_waste_management.db')
)

USERS_COLUMNS = {
    'role': "ALTER TABLE users ADD COLUMN role VARCHAR(30)",
    'current_role_since': "ALTER TABLE users ADD COLUMN current_role_since DATETIME",
    'role_switch_count': "ALTER TABLE users ADD COLUMN role_switch_count INTEGER DEFAULT 0",
    'last_role_switch': "ALTER TABLE users ADD COLUMN last_role_switch DATETIME",
    'is_verified_ngo': "ALTER TABLE users ADD COLUMN is_verified_ngo BOOLEAN DEFAULT 0",
    'ngo_verification_status': "ALTER TABLE users ADD COLUMN ngo_verification_status VARCHAR(20) DEFAULT 'none'",
    'latitude': "ALTER TABLE users ADD COLUMN latitude FLOAT",
    'longitude': "ALTER TABLE users ADD COLUMN longitude FLOAT",
    'address': "ALTER TABLE users ADD COLUMN address VARCHAR(300)"
}

FOOD_COLUMNS = {
    'donor_role_at_creation': "ALTER TABLE food_listings ADD COLUMN donor_role_at_creation VARCHAR(30)",
    'recipient_role_at_reservation': "ALTER TABLE food_listings ADD COLUMN recipient_role_at_reservation VARCHAR(30)"
}

ROLE_HISTORY_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS role_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    from_role VARCHAR(30) NOT NULL,
    to_role VARCHAR(30) NOT NULL,
    policy_result VARCHAR(20),
    policy_message TEXT,
    warning_acknowledged BOOLEAN DEFAULT 0,
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    success BOOLEAN DEFAULT 1,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
"""

def column_exists(cursor, table, column):
    cursor.execute(f"PRAGMA table_info({table})")
    cols = [row[1] for row in cursor.fetchall()]
    return column in cols


def migrate():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}. Make sure you've run the app at least once to create it.")
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print("🔧 Starting migration for dynamic role switching...")

    # Create role_history table
    print("→ Ensuring role_history table exists...")
    cur.execute(ROLE_HISTORY_TABLE_SQL)

    # Add new columns to users
    print("→ Adding columns to users table if missing...")
    for col, sql in USERS_COLUMNS.items():
        try:
            if not column_exists(cur, 'users', col):
                print(f"   - Adding users.{col}")
                cur.execute(sql)
        except Exception as e:
            print(f"   ! Skipping users.{col}: {e}")

    # Add new columns to food_listings
    print("→ Adding columns to food_listings table if missing...")
    for col, sql in FOOD_COLUMNS.items():
        try:
            if not column_exists(cur, 'food_listings', col):
                print(f"   - Adding food_listings.{col}")
                cur.execute(sql)
        except Exception as e:
            print(f"   ! Skipping food_listings.{col}: {e}")

    conn.commit()

    # Backfill basic defaults
    print("→ Backfilling default roles (donor->donor_individual, recipient->recipient_individual)...")
    try:
        cur.execute("UPDATE users SET role='donor_individual' WHERE role='donor'")
        cur.execute("UPDATE users SET role='recipient_individual' WHERE role='recipient'")
        cur.execute("UPDATE users SET role='home_user' WHERE role IS NULL OR role='' ")
        conn.commit()
    except Exception as e:
        print(f"   ! Backfill skipped: {e}")

    conn.close()
    print("✅ Migration complete.")

if __name__ == '__main__':
    migrate()
