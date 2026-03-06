# ML-Powered Food Waste Management and Recipe Recommender with Blockchain Transparency

A comprehensive Flask web application that connects donors, recipients, and home users to reduce food waste through blockchain transparency and AI-powered recipe recommendations.

## 🆕 NEW! LLM-Powered Recipe Generation

**Generate custom recipes using AI!** Now includes **FREE** Large Language Model integration:
- ⭐ **Google Gemini AI** (Free tier - 1,500 requests/day)
- 🤗 **Hugging Face** (Free alternative)
- 🎯 **Custom recipes** tailored to your exact ingredients
- 🍳 **Dietary preferences** (vegan, gluten-free, spicy, etc.)
- 🌍 **Cuisine styles** (Indian, Italian, Mexican, etc.)
- ⚡ **Quick setup** - Get your free API key in 2 minutes!

👉 **[Quick Start Guide](QUICK_START.md)** | **[Full Setup](LLM_SETUP_GUIDE.md)** | **[Technical Details](MODIFICATION_SUMMARY.md)**

## 🌟 Features

### Core Functionality
- **Unified Registration System**: Single registration flow with role selection after login
- **Dynamic Role Switching**: Side-by-side role buttons in navigation for instant switching
- **Public Blockchain History**: Complete transparency - all food transactions visible to everyone
- **Three User Roles**:
  - **Donor**: Add food listings, track donation status
  - **Recipient**: Browse, reserve, and confirm food consumption
  - **Home User**: Get ML-powered recipe recommendations from leftover ingredients

### Blockchain Transparency & Decentralization
- **Custom Python Blockchain**: Every donation, reservation, and delivery confirmation is recorded
- **SHA-256 Hashing**: Secure and tamper-proof transaction recording
- **Persistent Storage**: Blockchain data persists across server restarts
- **Public Blockchain History**: All transactions visible to every user for complete transparency
- **Decentralized Verification**: No central authority - community can verify all transactions
- **Transaction Details**: Users can view blockchain verification for any food item

### Machine Learning Recipe Recommender
- **Comprehensive Recipe Database**: 20+ authentic Indian recipes + international dishes
- **TF-IDF Vectorization**: Advanced text analysis for ingredient matching
- **Cosine Similarity**: Ranks recipes based on ingredient compatibility
- **Multi-Cultural Integration**: Indian recipes seamlessly mixed with international cuisine
- **Multiple API Sources**: Integrates with Spoonacular and TheMealDB APIs
- **Smart Caching**: Reduces API calls through intelligent result caching

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   cd C:\Users\saibo\Desktop\project
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (Optional)**
   ```bash
   # For enhanced recipe recommendations with Spoonacular API
   set SPOONACULAR_API_KEY=your_api_key_here
   
   # For production deployment (optional)
   set SECRET_KEY=your_secret_key_here
   ```
   
   > **Note**: The app works without API keys using the free TheMealDB API as fallback

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   - Open your web browser
   - Navigate to `http://127.0.0.1:5000`
   - Register a new account and select your role

## 📊 Database Schema

The application uses SQLite with the following tables:

### Users Table
```sql
- id (Primary Key)
- name (String, 100)
- email (String, 120, Unique)
- password_hash (String, 255)
- role (String, 20) - 'donor', 'recipient', 'home_user'
```

### Food Listings Table
```sql
- id (Primary Key)
- donor_id (Foreign Key -> users.id)
- item_name (String, 100)
- quantity (String, 50)
- expiry_time (String, 100)
- location (String, 200)
- recipient_id (Foreign Key -> users.id, Nullable)
- status (String, 20) - 'Available', 'Reserved', 'Feeded'
- block_hash (String, 64) - Latest blockchain hash
- created_at (DateTime)
```

### Blockchain Records Table
```sql
- id (Primary Key)
- index (Integer) - Block index
- data (Text) - JSON transaction data
- hash (String, 64) - Block hash
- prev_hash (String, 64) - Previous block hash
- timestamp (DateTime)
```

### Recipe Cache Table
```sql
- id (Primary Key)
- ingredients_text (Text)
- recipe_json (Text) - Cached recipe data
- similarity_score (Float)
- created_at (DateTime)
```

## 🔄 Role Switching Feature

One of the most innovative aspects of our platform is the **Dynamic Role Switching** capability. Users can instantly switch between all three roles without needing separate accounts.

### How to Switch Roles
1. **Navigation Dropdown**: Click on your current role in the top navigation bar
2. **Select New Role**: Choose from Donor, Recipient, or Home User
3. **Instant Switch**: Your role changes immediately with full access to that role's features
4. **Persistent Change**: Your role preference is saved in the database

### Benefits of Role Switching
- 🎭 **Experience Multiple Perspectives**: See the platform from all user viewpoints
- 🧪 **Easy Testing**: Test donor-recipient interactions with a single account
- 📚 **Learning**: Understand the complete food waste reduction ecosystem
- 🔄 **Flexibility**: Adapt your role based on your current needs
- 💡 **Discovery**: Explore features you might not have known about

### Use Cases
- **Individual Users**: Switch from donating excess food (Donor) to finding recipes for leftovers (Home User)
- **Cultural Diversity**: Get both Indian and international recipe recommendations
- **Organizations**: Staff can test all workflows without managing multiple accounts
- **Developers**: Comprehensive testing of all user journeys
- **Demonstrations**: Show all platform capabilities seamlessly

### Recipe Examples
**Indian Recipes Included:**
- Vegetable Biryani, Butter Chicken, Dal Tadka
- Aloo Gobi, Palak Paneer, Masala Dosa
- Sambar, Rajma, Tandoori Chicken
- Poha, Idli Sambar, Chole Bhature
- And many more authentic dishes!

**Smart Ingredient Matching:**
- Input: "rice, vegetables, spices" → Get Biryani recipes
- Input: "lentils, turmeric, cumin" → Get Dal varieties
- Input: "paneer, spinach" → Get Palak Paneer

## 🔗 API Endpoints

### Authentication Routes
- `GET/POST /register` - User registration
- `GET/POST /login` - User login  
- `GET /logout` - User logout
- `GET/POST /choose_role` - Role selection
- `GET /switch_role/<new_role>` - Switch user role instantly

### Donor Routes
- `GET /donor_dashboard` - Donor dashboard
- `POST /add_food` - Add new food listing

### Recipient Routes  
- `GET /recipient_dashboard` - Recipient dashboard
- `POST /reserve/<food_id>` - Reserve food item
- `POST /feeded/<food_id>` - Mark food as consumed

### Home User Routes
- `GET /home_user_dashboard` - Home user dashboard
- `POST /recommend_recipes` - Get ML recipe recommendations
- `POST /generate_llm_recipe` - **NEW!** Generate AI recipe with LLM
- `GET /llm_status` - **NEW!** Check LLM service availability

### Blockchain Routes
- `GET /blockchain_history` - Public blockchain history dashboard (all transactions)
- `GET /tx_details/<food_id>` - Get blockchain transaction details

## 🧠 Machine Learning Implementation

### TF-IDF Recipe Matching
```python
# Text preprocessing and vectorization
vectorizer = TfidfVectorizer(
    lowercase=True,
    token_pattern=r'\b[a-zA-Z]{2,}\b',
    stop_words='english'
)

# Cosine similarity calculation
similarities = cosine_similarity(user_vector, recipe_vectors)
```

### Recipe Sources
1. **Spoonacular API** (Primary - requires API key)
   - Comprehensive recipe database
   - Detailed nutritional information
   - Ingredient-based search

2. **TheMealDB API** (Fallback - free)
   - Free recipe database
   - No API key required
   - Good variety of international cuisines

## 🔐 Blockchain Implementation

### Block Structure
```python
class Block:
    - index: Block position in chain
    - timestamp: Block creation time
    - data: Transaction data (JSON)
    - prev_hash: Hash of previous block
    - hash: SHA-256 hash of current block
```

### Transaction Data Format
```json
{
    "food_id": 1,
    "donor_id": 2,
    "recipient_id": 3,
    "item_name": "Fresh vegetables",
    "status": "Reserved",
    "timestamp": "2023-10-21T17:30:00",
    "transaction_type": "food_transaction"
}
```

## 🎨 User Interface

### Design Features
- **Responsive Bootstrap 5 Layout**: Works on desktop and mobile
- **Role-based Dashboards**: Customized interface for each user type
- **Status Badges**: Visual blockchain verification indicators
- **Interactive Modals**: Transaction details and recipe instructions
- **Real-time Feedback**: Toast notifications for all actions

### Status Badge System
- 🔵 **Available**: Blue info badge
- 🟡 **Reserved**: Yellow warning badge with "On Blockchain" indicator
- 🟢 **Feeded**: Green success badge with "Blockchain Verified" indicator

## 🔧 Configuration

### Environment Variables
```bash
# Required for enhanced features
SPOONACULAR_API_KEY=your_spoonacular_api_key

# Optional security enhancement
SECRET_KEY=your_secret_key_for_sessions

# Database URL (defaults to SQLite)
DATABASE_URL=sqlite:///food_waste_management.db
```

### Getting Spoonacular API Key
1. Visit [Spoonacular API](https://spoonacular.com/food-api)
2. Sign up for a free account
3. Get your API key from the dashboard
4. Set the environment variable before running the app

## 🧪 Testing

### Manual Testing Workflow
1. **Register** a user account (only one needed now!)
2. **Test Role Switching**:
   - Use the role dropdown in navigation to switch between roles
   - Experience all three perspectives with one account
3. **Donor Flow**:
   - Switch to Donor role
   - Add food listing
   - Verify blockchain recording
4. **Recipient Flow**:
   - Switch to Recipient role
   - Browse available food
   - Reserve an item
   - Mark as feeded
   - Check transaction history
5. **Home User Flow**:
   - Switch to Home User role
   - Enter leftover ingredients
   - Get recipe recommendations
   - Check similarity scores

### Blockchain Verification
- Check transaction details modal
- Verify block hash integrity
- Test blockchain validation endpoint

## 📦 Dependencies

### Core Flask Dependencies
- `Flask==2.3.2` - Web framework
- `Flask-SQLAlchemy==3.0.5` - Database ORM
- `Werkzeug==2.3.6` - Password hashing and security

### Machine Learning Dependencies  
- `scikit-learn==1.3.0` - TF-IDF vectorization and cosine similarity
- `numpy==1.24.3` - Numerical computations

### API Integration
- `requests==2.31.0` - HTTP requests to recipe APIs

## 🚀 Deployment

### Development
```bash
python app.py
# Runs on http://127.0.0.1:5000 with debug mode
```

### Production Considerations
1. **Set SECRET_KEY environment variable**
2. **Use production WSGI server** (e.g., Gunicorn)
3. **Set up proper database** (PostgreSQL recommended)
4. **Configure reverse proxy** (Nginx)
5. **Enable HTTPS**
6. **Set up monitoring and logging**

## 🤝 Contributing

### Code Structure
```
/project
├── app.py              # Main Flask application
├── blockchain.py       # Blockchain implementation  
├── models.py          # Database models
├── ml_recipe.py       # ML recipe recommender
├── templates/         # HTML templates
│   ├── base.html
│   ├── register.html
│   ├── login.html
│   ├── choose_role.html
│   ├── donor_dashboard.html
│   ├── recipient_dashboard.html
│   └── home_user_dashboard.html
├── static/           # Static files (CSS, JS, images)
├── requirements.txt  # Python dependencies
└── README.md        # Project documentation
```

### Development Guidelines
- Follow PEP 8 Python style guide
- Add comments for complex blockchain operations
- Test ML recommendations with various ingredient combinations
- Ensure responsive design for all templates
- Validate blockchain integrity regularly

## 🐛 Troubleshooting

### Common Issues

1. **ModuleNotFoundError**: Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

2. **API Rate Limiting**: 
   - Use your own Spoonacular API key
   - App falls back to free TheMealDB API

3. **Database Issues**: Delete `food_waste_management.db` to reset

4. **Blockchain Corruption**: 
   - Check `is_chain_valid()` endpoint
   - Reset database if necessary

5. **Recipe Recommendations Not Working**:
   - Check internet connection
   - Verify API endpoints are accessible
   - Try different ingredient combinations

## 📄 License

This project is created for educational and demonstration purposes. Feel free to use and modify according to your needs.

## 🙏 Acknowledgments

- **Spoonacular API** for comprehensive recipe data
- **TheMealDB** for free recipe API access
- **Bootstrap 5** for responsive UI components
- **Flask** community for excellent documentation
- **scikit-learn** for machine learning capabilities

---

**Made with ❤️ to reduce food waste and promote sustainable living**