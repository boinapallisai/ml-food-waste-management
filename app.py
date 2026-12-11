import os
from datetime import datetime
import requests
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, FoodListing, BlockchainRecord, RecipeCache, RoleHistory
from blockchain import Blockchain
from ml_recipe import RecipeRecommender
from llm_recipe_generator import LLMRecipeGenerator
from location_ml import LocationFinder, knn_find_food, smart_food_recommendations

# Global blockchain instance
food_blockchain = None

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_PATH = os.environ.get('DATABASE_PATH', os.path.join(BASE_DIR, 'food_waste_management.db'))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + DATABASE_PATH
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)

# Initialize ML recommender
spoonacular_key = os.environ.get('SPOONACULAR_API_KEY')
recipe_recommender = RecipeRecommender(api_key=spoonacular_key)

# Initialize LLM recipe generator
llm_recipe_generator = LLMRecipeGenerator()

# Initialize location finder
location_finder = LocationFinder()

@app.context_processor
def inject_role_flags():
    """Inject role-related flags into all templates"""
    user_can_access_ngo = False
    if 'user_id' in session:
        try:
            u = User.query.get(session['user_id'])
            if u:
                user_can_access_ngo = bool((getattr(u, 'is_verified_ngo', False)) or (getattr(u, 'ngo_verification_status', '') == 'approved'))
        except Exception:
            user_can_access_ngo = False
    return dict(user_can_access_ngo=user_can_access_ngo)

def create_tables():
    """Create database tables and initialize blockchain"""
    global food_blockchain
    with app.app_context():
        db.create_all()
        # Best-effort schema migration for new role system (SQLite add-columns)
        try:
            from migrate_role_system import migrate as run_migration
            run_migration()
        except Exception:
            pass
        # Initialize blockchain
        food_blockchain = Blockchain()

# Authentication Routes
@app.route('/')
def index():
    """Home page - redirect to login if not authenticated"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if not user.role:
        return redirect(url_for('choose_role'))
    
    # Expose NGO capability to templates
    g.user_can_access_ngo = bool((getattr(user, 'is_verified_ngo', False)) or (getattr(user, 'ngo_verification_status', '') == 'approved'))
    
    # Redirect to appropriate dashboard based on role (support enhanced roles)
    base_role = 'home_user'
    if user.role and user.role.startswith('donor'):
        base_role = 'donor'
    elif user.role and user.role.startswith('recipient'):
        base_role = 'recipient'
    elif user.role == 'home_user':
        base_role = 'home_user'
    
    if base_role == 'donor':
        return redirect(url_for('donor_dashboard'))
    elif base_role == 'recipient':
        return redirect(url_for('recipient_dashboard'))
    else:
        return redirect(url_for('home_user_dashboard'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please login instead.', 'warning')
            return redirect(url_for('login'))
        
        # Create new user
        password_hash = generate_password_hash(password)
        new_user = User(name=name, email=email, password_hash=password_hash)
        
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'danger')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Email and password are required.', 'danger')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            # Normalize session base role
            base_role = 'home_user'
            if user.role and user.role.startswith('donor'):
                base_role = 'donor'
            elif user.role and user.role.startswith('recipient'):
                base_role = 'recipient'
            elif user.role == 'home_user':
                base_role = 'home_user'
            session['user_role'] = base_role
            
            if user.role:
                flash(f'Welcome back, {user.name}!', 'success')
                return redirect(url_for('index'))
            else:
                return redirect(url_for('choose_role'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/choose_role', methods=['GET', 'POST'])
def choose_role():
    """Role selection page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if not user:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        role = request.form.get('role')
        
        if role not in ['donor', 'recipient', 'home_user']:
            flash('Please select a valid role.', 'danger')
            return render_template('choose_role.html')
        
        user.role = role
        session['user_role'] = role
        
        try:
            db.session.commit()
            flash(f'Role set successfully! Welcome, {role.replace("_", " ").title()}!', 'success')
            return redirect(url_for('index'))
        except Exception as e:
            db.session.rollback()
            flash('Failed to set role. Please try again.', 'danger')
    
    return render_template('choose_role.html')

@app.route('/switch_role/<new_role>')
def switch_role(new_role):
    """Switch user role with policy enforcement and history logging"""
    from role_policy import role_policy, TransitionResult

    if 'user_id' not in session:
        flash('Please login first.', 'danger')
        return redirect(url_for('login'))

    # Accept both legacy roles and enhanced roles
    valid_roles = ['donor', 'recipient', 'home_user',
                   'donor_individual', 'donor_restaurant', 'donor_ngo',
                   'recipient_individual', 'recipient_ngo']
    if new_role not in valid_roles:
        flash('Invalid role selected.', 'danger')
        return redirect(url_for('index'))

    user = User.query.get(session['user_id'])
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('login'))

    old_role = user.role or 'home_user'

    # Normalize legacy target roles to enhanced values
    legacy_map = {'donor': 'donor_individual', 'recipient': 'recipient_individual', 'home_user': 'home_user'}
    target_role = legacy_map.get(new_role, new_role)

    # Build minimal switch history for rate limiting (latest first)
    recent_history = []
    try:
        from models import RoleHistory  # local import to avoid cycles
        recent_entries = RoleHistory.query.filter_by(user_id=user.id).order_by(RoleHistory.timestamp.desc()).limit(20).all()
        recent_history = [{
            'timestamp': (h.timestamp.isoformat() + 'Z') if h.timestamp else ''
        } for h in recent_entries]
    except Exception:
        recent_history = []

    # Check NGO verification status
    is_verified_ngo = getattr(user, 'is_verified_ngo', False) or getattr(user, 'ngo_verification_status', '') == 'approved'

    result, message = role_policy.check_transition(old_role, target_role, user_verification_status=is_verified_ngo, switch_history=recent_history)

    # Always attempt to log the attempt (do not fail switching if logging fails)
    role_history = None
    try:
        role_history = RoleHistory(
            user_id=user.id,
            from_role=old_role,
            to_role=target_role,
            policy_result=result.value,
            policy_message=message,
            ip_address=request.headers.get('X-Forwarded-For', request.remote_addr),
            user_agent=request.headers.get('User-Agent'),
            success=(result != TransitionResult.BLOCKED)
        )
        db.session.add(role_history)
        db.session.flush()
    except Exception as log_err:
        try:
            db.session.rollback()
        except Exception:
            pass
        print(f"[switch_role] Failed to log role history: {log_err}")

    try:
        if result == TransitionResult.BLOCKED:
            # Ensure log is persisted if we have one
            try:
                if role_history is not None:
                    db.session.add(role_history)
                    db.session.commit()
            except Exception:
                db.session.rollback()
            flash(message, 'warning')
            return redirect(url_for('index'))

        # Apply role switch for ALLOWED and WARNING (commit first, then update session)
        user.role = target_role
        user.last_role_switch = datetime.utcnow()
        user.role_switch_count = (user.role_switch_count or 0) + 1

        db.session.commit()

        # Update session base role only after successful commit to avoid mismatch
        base_role = 'donor' if target_role.startswith('donor') else ('recipient' if target_role.startswith('recipient') else 'home_user')
        session['user_role'] = base_role

        if result == TransitionResult.WARNING:
            flash(message, 'warning')
        else:
            role_name = target_role.replace('_', ' ').title()
            flash(f'🔄 Role switched to {role_name}!', 'success')
        return redirect(url_for('index'))
    except Exception as e:
        import traceback
        traceback.print_exc()
        try:
            db.session.rollback()
        except Exception:
            pass
        flash('Failed to switch role. Please try again.', 'danger')
        return redirect(url_for('index'))

# Donor Routes
@app.route('/donor_dashboard')
def donor_dashboard():
    """Donor dashboard"""
    if 'user_id' not in session or session.get('user_role') != 'donor':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    food_listings = FoodListing.query.filter_by(donor_id=user.id).order_by(FoodListing.created_at.desc()).all()
    
    return render_template('donor_dashboard.html', food_listings=food_listings)

@app.route('/add_food', methods=['POST'])
def add_food():
    """Add food listing"""
    if 'user_id' not in session or session.get('user_role') != 'donor':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    item_name = request.form.get('item_name')
    quantity = request.form.get('quantity')
    expiry_time = request.form.get('expiry_time')
    location = request.form.get('location')
    latitude = request.form.get('latitude')
    longitude = request.form.get('longitude')
    
    if not all([item_name, quantity, expiry_time, location]):
        flash('All fields are required.', 'danger')
        return redirect(url_for('donor_dashboard'))
    
    # Create food listing
    food_listing = FoodListing(
        donor_id=session['user_id'],
        item_name=item_name,
        quantity=quantity,
        expiry_time=expiry_time,
        location=location,
        latitude=float(latitude) if latitude else None,
        longitude=float(longitude) if longitude else None,
        status='Available'
    )
    # Record donor role context (enhanced role string)
    try:
        user = User.query.get(session['user_id'])
        if user and user.role:
            setattr(food_listing, '_current_user_role', user.role)
    except Exception:
        pass
    
    try:
        db.session.add(food_listing)
        db.session.flush()  # Get the ID
        
        # Add to blockchain
        block = food_blockchain.add_food_transaction(
            food_id=food_listing.id,
            donor_id=session['user_id'],
            recipient_id=None,
            item_name=item_name,
            status='Donated'
        )
        
        food_listing.block_hash = block.hash
        db.session.commit()
        
        flash('Food listing added successfully and recorded on blockchain! ✅', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Failed to add food listing. Please try again.', 'danger')
    
    return redirect(url_for('donor_dashboard'))

# Recipient Routes
@app.route('/recipient_dashboard')
def recipient_dashboard():
    """Recipient dashboard"""
    if 'user_id' not in session or session.get('user_role') != 'recipient':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    # Get available food listings
    available_foods = FoodListing.query.filter_by(status='Available').order_by(FoodListing.created_at.desc()).all()
    
    # Get reserved foods by this recipient
    reserved_foods = FoodListing.query.filter_by(recipient_id=session['user_id'], status='Reserved').all()
    
    # Get feeded foods by this recipient
    feeded_foods = FoodListing.query.filter_by(recipient_id=session['user_id'], status='Feeded').all()
    
    return render_template('recipient_dashboard.html', 
                         available_foods=available_foods,
                         reserved_foods=reserved_foods,
                         feeded_foods=feeded_foods)

@app.route('/reserve/<int:food_id>', methods=['POST'])
def reserve_food(food_id):
    """Reserve food item"""
    if 'user_id' not in session or session.get('user_role') != 'recipient':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    food_listing = FoodListing.query.get_or_404(food_id)
    
    # Prevent reserving own listing
    if food_listing.donor_id == session['user_id']:
        flash('You cannot reserve your own listing.', 'warning')
        return redirect(url_for('recipient_dashboard'))
    
    if food_listing.status != 'Available':
        flash('This food item is no longer available.', 'warning')
        return redirect(url_for('recipient_dashboard'))
    
    try:
        # Update food listing
        food_listing.recipient_id = session['user_id']
        food_listing.status = 'Reserved'
        
        # Record recipient role context (enhanced role string)
        try:
            user = User.query.get(session['user_id'])
            if user and user.role:
                setattr(food_listing, '_current_user_role', user.role)
        except Exception:
            pass
        
        # Add to blockchain
        block = food_blockchain.add_food_transaction(
            food_id=food_id,
            donor_id=food_listing.donor_id,
            recipient_id=session['user_id'],
            item_name=food_listing.item_name,
            status='Reserved'
        )
        
        food_listing.block_hash = block.hash
        db.session.commit()
        
        flash('Food reserved successfully and recorded on blockchain! 🔒', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Failed to reserve food. Please try again.', 'danger')
    
    return redirect(url_for('recipient_dashboard'))

@app.route('/feeded/<int:food_id>', methods=['POST'])
def mark_feeded(food_id):
    """Mark food as feeded (consumed)"""
    if 'user_id' not in session or session.get('user_role') != 'recipient':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    food_listing = FoodListing.query.get_or_404(food_id)
    
    if food_listing.recipient_id != session['user_id'] or food_listing.status != 'Reserved':
        flash('You can only mark your reserved items as feeded.', 'danger')
        return redirect(url_for('recipient_dashboard'))
    
    try:
        # Update food listing
        food_listing.status = 'Feeded'
        # Record recipient role context (enhanced role string)
        try:
            user = User.query.get(session['user_id'])
            if user and user.role:
                setattr(food_listing, '_current_user_role', user.role)
        except Exception:
            pass
        
        # Add to blockchain
        block = food_blockchain.add_food_transaction(
            food_id=food_id,
            donor_id=food_listing.donor_id,
            recipient_id=session['user_id'],
            item_name=food_listing.item_name,
            status='Feeded'
        )
        
        food_listing.block_hash = block.hash
        db.session.commit()
        
        flash('Marked as feeded - blockchain updated! ✅', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Failed to mark as feeded. Please try again.', 'danger')
    
    return redirect(url_for('recipient_dashboard'))

# Home User Routes
@app.route('/home_user_dashboard')
def home_user_dashboard():
    """Home user dashboard"""
    if 'user_id' not in session or session.get('user_role') != 'home_user':
        flash('Access denied.', 'danger')
        return redirect(url_for('login'))
    
    return render_template('home_user_dashboard.html')

@app.route('/recommend_recipes', methods=['POST'])
def recommend_recipes():
    """Get recipe recommendations"""
    if 'user_id' not in session or session.get('user_role') != 'home_user':
        return jsonify({'error': 'Access denied'}), 403
    
    ingredients = request.form.get('ingredients', '').strip()
    
    if not ingredients:
        return jsonify({'error': 'Please enter some ingredients'}), 400
    
    try:
        # Get recipe recommendations (now includes Indian recipes)
        recipes = recipe_recommender.get_recipe_recommendations(ingredients)
        
        # Cache results (optional)
        if recipes:
            recipe_recommender.cache_recipe_results(ingredients, recipes)
        
        return jsonify({'recipes': recipes})
    
    except Exception as e:
        print(f"Error getting recommendations: {e}")
        return jsonify({'error': 'Failed to get recommendations. Please try again.'}), 500


@app.route('/generate_llm_recipe', methods=['POST'])
def generate_llm_recipe():
    """Generate a recipe using LLM AI"""
    if 'user_id' not in session or session.get('user_role') != 'home_user':
        return jsonify({'error': 'Access denied'}), 403
    
    ingredients = request.form.get('ingredients', '').strip()
    preferences = request.form.get('preferences', '').strip()
    
    if not ingredients:
        return jsonify({'error': 'Please enter some ingredients'}), 400
    
    try:
        # Debug: Check LLM status
        print(f"\n=== LLM Recipe Generation Debug ===")
        print(f"LLM Available: {llm_recipe_generator.is_available()}")
        print(f"Has Gemini Model: {llm_recipe_generator.gemini_model is not None}")
        print(f"Ingredients: {ingredients}")
        print(f"Preferences: {preferences}")
        
        # Generate recipe using LLM
        recipe = llm_recipe_generator.generate_recipe(ingredients, preferences)
        
        print(f"Recipe Generated: {recipe['title']}")
        print(f"Source: {recipe.get('source', 'unknown')}")
        print(f"==================================\n")
        
        # Format for frontend consistency
        formatted_recipe = {
            'title': recipe['title'],
            'image': recipe.get('image', 'https://via.placeholder.com/300x200?text=AI+Recipe'),
            'ingredients': recipe['ingredients'],
            'instructions': recipe['instructions'],
            'cooking_time': recipe.get('cooking_time', 'Varies'),
            'servings': recipe.get('servings', 'Varies'),
            'difficulty': recipe.get('difficulty', 'Medium'),
            'source': recipe.get('source', 'AI Generated'),
            'similarity_score': 1.0,  # LLM recipes are custom-generated
            'llm_generated': True
        }
        
        return jsonify({'recipe': formatted_recipe, 'llm_available': llm_recipe_generator.is_available()})
    
    except Exception as e:
        print(f"\n❌ Error generating LLM recipe: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Failed to generate recipe. Please try again.'}), 500


@app.route('/llm_status')
def llm_status():
    """Check if LLM service is available"""
    if 'user_id' not in session:
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify({
        'available': llm_recipe_generator.is_available(),
        'has_gemini': llm_recipe_generator.gemini_model is not None,
        'has_huggingface': llm_recipe_generator.hf_available
    })

# NGO Verification minimal flow
@app.route('/ngo_verification')
def ngo_verification_page():
    if 'user_id' not in session:
        flash('Please login first.', 'danger')
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('ngo_verification.html', user=user)

@app.route('/start_ngo_verification', methods=['POST'])
def start_ngo_verification():
    if 'user_id' not in session:
        flash('Please login first.', 'danger')
        return redirect(url_for('login'))
    try:
        user = User.query.get(session['user_id'])
        user.ngo_verification_status = 'pending'
        db.session.commit()
        flash('NGO verification started. Our team will review your submission shortly.', 'info')
    except Exception as e:
        db.session.rollback()
        flash('Failed to start NGO verification. Please try again.', 'danger')
    return redirect(url_for('ngo_verification_page'))


# Location-based ML Routes (DISABLED - no location fields in database)
@app.route('/api/nearby_food', methods=['POST'])
def find_nearby_food_api():
    """Find nearby food using KNN ML algorithm"""
    return jsonify({'error': 'Location features are disabled'}), 501
    
    if 'user_id' not in session or session.get('user_role') != 'recipient':
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        data = request.get_json()
        user_lat = float(data.get('latitude'))
        user_lon = float(data.get('longitude'))
        max_distance = float(data.get('max_distance', 50.0))  # Default 50km
        k = int(data.get('k', 10))  # Default 10 nearest
        
        # Get all available food listings
        available_foods = FoodListing.query.filter_by(status='Available').all()
        
        # Convert to dict format for ML processing
        food_data = []
        for food in available_foods:
            if food.latitude and food.longitude:
                food_data.append({
                    'id': food.id,
                    'item_name': food.item_name,
                    'quantity': food.quantity,
                    'expiry_time': food.expiry_time,
                    'location': food.location,
                    'latitude': food.latitude,
                    'longitude': food.longitude,
                    'donor_id': food.donor_id,
                    'created_at': food.created_at.isoformat() if food.created_at else None
                })
        
        # Use KNN to find nearby food
        nearby_foods = knn_find_food(user_lat, user_lon, food_data, k, max_distance)
        
        return jsonify({
            'success': True,
            'count': len(nearby_foods),
            'foods': nearby_foods
        })
    
    except Exception as e:
        print(f"Error finding nearby food: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/smart_recommendations', methods=['POST'])
def smart_food_recommendations_api():
    """Smart food recommendations using KNN with preferences"""
    return jsonify({'error': 'Location features are disabled'}), 501
    
    if 'user_id' not in session or session.get('user_role') != 'recipient':
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        data = request.get_json()
        user_lat = float(data.get('latitude'))
        user_lon = float(data.get('longitude'))
        preferences = data.get('preferences', {})
        k = int(data.get('k', 10))
        
        # Get all available food listings
        available_foods = FoodListing.query.filter_by(status='Available').all()
        
        # Convert to dict format
        food_data = []
        for food in available_foods:
            if food.latitude and food.longitude:
                food_data.append({
                    'id': food.id,
                    'item_name': food.item_name,
                    'quantity': food.quantity,
                    'expiry_time': food.expiry_time,
                    'location': food.location,
                    'latitude': food.latitude,
                    'longitude': food.longitude,
                    'donor_id': food.donor_id,
                    'urgency_score': 0.5,  # Can be calculated based on expiry
                    'quantity_score': 0.5,  # Can be calculated based on quantity
                    'food_type': food.item_name  # Simplified
                })
        
        # Use KNN with features
        recommendations = smart_food_recommendations(user_lat, user_lon, preferences, food_data, k)
        
        return jsonify({
            'success': True,
            'count': len(recommendations),
            'recommendations': recommendations
        })
    
    except Exception as e:
        print(f"Error getting smart recommendations: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/food_clusters', methods=['GET'])
def get_food_clusters():
    """Get clustered food donation hotspots using DBSCAN"""
    return jsonify({'error': 'Location features are disabled'}), 501
    
    if 'user_id' not in session:
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        # Get all available food listings with coordinates
        available_foods = FoodListing.query.filter_by(status='Available').all()
        
        food_data = []
        for food in available_foods:
            if food.latitude and food.longitude:
                food_data.append({
                    'id': food.id,
                    'item_name': food.item_name,
                    'latitude': food.latitude,
                    'longitude': food.longitude,
                    'location': food.location
                })
        
        # Cluster locations
        clusters = location_finder.cluster_locations(food_data, eps_km=5.0, min_samples=2)
        
        return jsonify({
            'success': True,
            'clusters': clusters
        })
    
    except Exception as e:
        print(f"Error clustering food: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/reverse_geocode', methods=['POST'])
def reverse_geocode_api():
    """Convert coordinates to a human-readable address using Nominatim"""
    if 'user_id' not in session:
        return jsonify({'error': 'Access denied'}), 403
    try:
        data = request.get_json() or {}
        lat = data.get('latitude')
        lon = data.get('longitude')
        if lat is None or lon is None:
            return jsonify({'error': 'latitude and longitude are required'}), 400
        resp = requests.get(
            'https://nominatim.openstreetmap.org/reverse',
            params={'lat': lat, 'lon': lon, 'format': 'json'},
            headers={'User-Agent': 'FoodWasteMgmt/1.0 (demo)'}
        )
        if resp.status_code != 200:
            return jsonify({'error': 'Reverse geocoding service unavailable'}), 502
        data = resp.json()
        address = data.get('display_name')
        if not address:
            return jsonify({'error': 'Address not found'}), 404
        return jsonify({'success': True, 'address': address})
    except Exception as e:
        print(f"Error reverse geocoding: {e}")
        return jsonify({'error': 'Failed to reverse geocode'}), 500

@app.route('/api/geocode', methods=['POST'])
def geocode_address_api():
    """Convert address to coordinates using OpenStreetMap Nominatim"""
    if 'user_id' not in session:
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        data = request.get_json() or {}
        address = data.get('address')
        
        if not address:
            return jsonify({'error': 'Address is required'}), 400
        
        resp = requests.get(
            'https://nominatim.openstreetmap.org/search',
            params={'q': address, 'format': 'json', 'limit': 1},
            headers={'User-Agent': 'FoodWasteMgmt/1.0 (demo)'}
        )
        if resp.status_code != 200:
            return jsonify({'error': 'Geocoding service unavailable'}), 502
        results = resp.json()
        if not results:
            return jsonify({'error': 'Address not found'}), 404
        lat = float(results[0]['lat'])
        lon = float(results[0]['lon'])
        return jsonify({'success': True, 'latitude': lat, 'longitude': lon})
    except Exception as e:
        print(f"Error geocoding: {e}")
        return jsonify({'error': 'Failed to geocode address'}), 500


@app.route('/update_location', methods=['POST'])
def update_user_location():
    """Update user's location"""
    return jsonify({'error': 'Location features are disabled'}), 501
    
    if 'user_id' not in session:
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        data = request.get_json()
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        address = data.get('address')
        
        user = User.query.get(session['user_id'])
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user.latitude = float(latitude) if latitude else None
        user.longitude = float(longitude) if longitude else None
        user.address = address
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Location updated successfully'
        })
    
    except Exception as e:
        db.session.rollback()
        print(f"Error updating location: {e}")
        return jsonify({'error': str(e)}), 500


# Blockchain transparency routes
@app.route('/blockchain_history')
def blockchain_history():
    """Public blockchain history - shows all food transactions for transparency"""
    if 'user_id' not in session:
        flash('Please login to view blockchain history.', 'warning')
        return redirect(url_for('login'))
    
    # Get all food listings with their blockchain transactions
    food_listings = FoodListing.query.order_by(FoodListing.created_at.desc()).all()
    
    # Get complete blockchain for verification
    blockchain_valid = food_blockchain.is_chain_valid()
    total_blocks = len(food_blockchain.chain)
    
    # Get all blockchain transactions
    all_transactions = []
    for block in food_blockchain.chain:
        if isinstance(block.data, dict) and block.data.get('transaction_type') == 'food_transaction':
            # Get food and user details
            food_id = block.data.get('food_id')
            food_item = FoodListing.query.get(food_id) if food_id else None
            
            donor = User.query.get(block.data.get('donor_id')) if block.data.get('donor_id') else None
            recipient = User.query.get(block.data.get('recipient_id')) if block.data.get('recipient_id') else None
            
            transaction = {
                'block': block,
                'food_item': food_item,
                'donor': donor,
                'recipient': recipient,
                'data': block.data
            }
            all_transactions.append(transaction)
    
    return render_template('blockchain_history.html', 
                         food_listings=food_listings,
                         all_transactions=all_transactions,
                         blockchain_valid=blockchain_valid,
                         total_blocks=total_blocks)

@app.route('/tx_details/<int:food_id>')
def transaction_details(food_id):
    """Get blockchain transaction details for a food item"""
    if 'user_id' not in session:
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        transactions = food_blockchain.get_transactions_for_food(food_id)
        
        if not transactions:
            return jsonify({'error': 'No transactions found'}), 404
        
        # Get the latest transaction
        latest_tx = transactions[-1] if transactions else None
        
        return jsonify({
            'food_id': food_id,
            'latest_transaction': latest_tx,
            'all_transactions': transactions,
            'blockchain_valid': food_blockchain.is_chain_valid()
        })
    
    except Exception as e:
        print(f"Error getting transaction details: {e}")
        return jsonify({'error': 'Failed to get transaction details'}), 500

@app.route('/role_history')
def get_role_history():
    """Return the current user's role switch history (JSON)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Access denied'}), 403
    try:
        entries = RoleHistory.query.filter_by(user_id=session['user_id']).order_by(RoleHistory.timestamp.desc()).limit(100).all()
        return jsonify({
            'history': [
                {
                    'from_role': e.from_role,
                    'to_role': e.to_role,
                    'policy_result': e.policy_result,
                    'message': e.policy_message,
                    'timestamp': e.timestamp.isoformat() + 'Z',
                    'success': e.success
                } for e in entries
            ]
        })
    except Exception as e:
        print(f"Error getting role history: {e}")
        return jsonify({'error': 'Failed to fetch role history'}), 500

create_tables()

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', '5000')),
        debug=os.environ.get('FLASK_DEBUG', '0') == '1'
    )
