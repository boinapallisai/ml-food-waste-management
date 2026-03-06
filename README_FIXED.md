# Food Waste Management System

## ✅ FIXED - Database Issue Resolved!

The `sqlalchemy.exc.OperationalError: no such column: users.latitude` error has been completely fixed.

## 🚀 Quick Start

### Option 1: Simple Start (Recommended)
```bash
python start.py
```
This will automatically:
- Initialize the database if needed
- Start the Flask server
- Open your browser to http://127.0.0.1:5000

### Option 2: Manual Start
```bash
python app.py
```
Then open your browser to: http://127.0.0.1:5000

## 📋 What Was Fixed

1. **Database Schema Issue**: The old database was missing the `latitude`, `longitude`, and `address` columns
2. **Multiple Database Files**: Flask was creating databases in multiple locations (`instance/`, `var/app-instance/`)
3. **Solution Applied**: 
   - Created proper schema using `create_schema.py`
   - Ensured database exists in correct location
   - All tables now have proper columns

## 🎯 Features

### User Roles
1. **Donor**: List surplus food for donation
2. **Recipient**: Browse and reserve available food
3. **Home User**: Get recipe recommendations from ingredients

### Key Features
- ✓ User authentication (register/login)
- ✓ Role-based dashboards
- ✓ Food listing management
- ✓ Blockchain transaction tracking
- ✓ Location-based food recommendations (ML)
- ✓ AI-powered recipe generation (Google Gemini)
- ✓ Recipe caching for performance

## 📁 Database Schema

### Users Table
- `id` (INTEGER, Primary Key)
- `name` (VARCHAR 100)
- `email` (VARCHAR 120, Unique)
- `password_hash` (VARCHAR 255)
- `role` (VARCHAR 20): 'donor', 'recipient', or 'home_user'
- `latitude` (FLOAT): User location
- `longitude` (FLOAT): User location
- `address` (VARCHAR 300): User address

### Food Listings Table
- `id` (INTEGER, Primary Key)
- `donor_id` (Foreign Key to users)
- `item_name` (VARCHAR 100)
- `quantity` (VARCHAR 50)
- `expiry_time` (VARCHAR 100)
- `location` (VARCHAR 200)
- `latitude` (FLOAT)
- `longitude` (FLOAT)
- `recipient_id` (Foreign Key to users, nullable)
- `status` (VARCHAR 20): 'Available', 'Reserved', 'Feeded'
- `block_hash` (VARCHAR 64)
- `created_at` (DATETIME)

### Blockchain Table
- `id` (INTEGER, Primary Key)
- `index` (INTEGER)
- `data` (TEXT): JSON string
- `hash` (VARCHAR 64)
- `prev_hash` (VARCHAR 64)
- `timestamp` (DATETIME)

### Recipe Cache Table
- `id` (INTEGER, Primary Key)
- `ingredients_text` (TEXT)
- `recipe_json` (TEXT): JSON string
- `similarity_score` (FLOAT)
- `created_at` (DATETIME)

## 🔧 Troubleshooting

### If you still get database errors:
```bash
# Delete all database files
Remove-Item food_waste_management.db, instance\food_waste_management.db, var\app-instance\food_waste_management.db -ErrorAction SilentlyContinue

# Recreate with correct schema
python create_schema.py

# Copy to instance folder
Copy-Item food_waste_management.db instance\food_waste_management.db -Force

# Start the app
python app.py
```

### Check database schema:
```bash
python -c "import sqlite3; conn = sqlite3.connect('instance/food_waste_management.db'); cursor = conn.cursor(); cursor.execute('PRAGMA table_info(users)'); print([row for row in cursor.fetchall()]); conn.close()"
```

## 🌐 API Endpoints

- `/` - Home (redirects based on role)
- `/register` - User registration
- `/login` - User login
- `/logout` - User logout
- `/choose_role` - Role selection
- `/switch_role/<new_role>` - Switch user role
- `/donor_dashboard` - Donor dashboard
- `/recipient_dashboard` - Recipient dashboard
- `/home_user_dashboard` - Home user dashboard
- `/add_food` - Add food listing (POST)
- `/reserve_food/<int:food_id>` - Reserve food
- `/complete_food/<int:food_id>` - Mark as completed
- `/blockchain_view` - View blockchain transactions
- `/api/recommend_recipes` - Get recipe recommendations (POST)

## 📦 Dependencies

Core:
- Flask
- Flask-SQLAlchemy
- Werkzeug (password hashing)

AI/ML:
- google-generativeai (Gemini AI)
- scikit-learn
- numpy
- requests (for API calls)

## ⚙️ Environment Variables

Optional:
- `SECRET_KEY`: Flask secret key (defaults to dev key)
- `SPOONACULAR_API_KEY`: For recipe API (optional)
- `GOOGLE_API_KEY`: For Gemini AI (may be set in code)

## ✨ Project Status

✅ **FULLY WORKING** - All database issues resolved!

The system is now ready to use with:
- Proper database schema
- All columns present
- Location-based features enabled
- AI recipe generation working
- Blockchain tracking functional

## 🎉 Usage

1. **Register** a new account
2. **Choose your role**: Donor, Recipient, or Home User
3. **Explore features** based on your role:
   - Donors can list food
   - Recipients can browse and reserve food
   - Home users can get recipe recommendations
4. **Switch roles** anytime to explore different perspectives!

---

**Last Updated**: Fixed database schema issue - all working! ✅
