from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=True)  # supports subtypes e.g., donor_individual, recipient_ngo, home_user

    # Enhanced role/verification fields (nullable for backwards compatibility)
    current_role_since = db.Column(db.DateTime, default=datetime.utcnow)
    role_switch_count = db.Column(db.Integer, default=0)
    last_role_switch = db.Column(db.DateTime)
    is_verified_ngo = db.Column(db.Boolean, default=False)
    ngo_verification_status = db.Column(db.String(20), default='none')  # none, pending, approved, rejected

    # Optional location fields (may exist in schema via create_schema.py)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    address = db.Column(db.String(300))
    
    # Relationships
    donated_foods = db.relationship('FoodListing', foreign_keys='FoodListing.donor_id', backref='donor', lazy=True)
    reserved_foods = db.relationship('FoodListing', foreign_keys='FoodListing.recipient_id', backref='recipient', lazy=True)
    role_history = db.relationship('RoleHistory', backref='user', lazy=True, order_by='RoleHistory.timestamp.desc()')
    
    def __repr__(self):
        return f'<User {self.email}>'

class RoleHistory(db.Model):
    __tablename__ = 'role_history'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    from_role = db.Column(db.String(30), nullable=False)
    to_role = db.Column(db.String(30), nullable=False)
    policy_result = db.Column(db.String(20))  # allowed, warning, blocked
    policy_message = db.Column(db.Text)
    warning_acknowledged = db.Column(db.Boolean, default=False)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    success = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<RoleHistory {self.user_id}: {self.from_role} -> {self.to_role}>'

class FoodListing(db.Model):
    __tablename__ = 'food_listings'
    
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.String(50), nullable=False)
    expiry_time = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    
    # Optional coordinates if available
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    status = db.Column(db.String(20), default='Available')  # 'Available', 'Reserved', 'Feeded'
    block_hash = db.Column(db.String(64), nullable=True)  # Latest blockchain hash
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Role context (optional)
    donor_role_at_creation = db.Column(db.String(30))
    recipient_role_at_reservation = db.Column(db.String(30))
    
    def __repr__(self):
        return f'<FoodListing {self.item_name}>'

class BlockchainRecord(db.Model):
    __tablename__ = 'blockchain'
    
    id = db.Column(db.Integer, primary_key=True)
    index = db.Column(db.Integer, nullable=False)
    data = db.Column(db.Text, nullable=False)  # JSON string
    hash = db.Column(db.String(64), nullable=False)
    prev_hash = db.Column(db.String(64), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<BlockchainRecord {self.index}>'

class RecipeCache(db.Model):
    __tablename__ = 'recipes_cache'
    
    id = db.Column(db.Integer, primary_key=True)
    ingredients_text = db.Column(db.Text, nullable=False)
    recipe_json = db.Column(db.Text, nullable=False)  # JSON string
    similarity_score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<RecipeCache {self.id}>'
