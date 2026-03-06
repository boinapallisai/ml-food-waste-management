"""
Enhanced database models for dynamic role switching system
Extends existing models with role history tracking, NGO verification, and audit logs
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from sqlalchemy import event
import json

db = SQLAlchemy()

class User(db.Model):
    """Enhanced User model with role history and verification"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(30), nullable=True, default='home_user')  # Extended for subtypes
    
    # Enhanced role tracking
    current_role_since = db.Column(db.DateTime, default=datetime.utcnow)
    role_switch_count = db.Column(db.Integer, default=0)
    last_role_switch = db.Column(db.DateTime)
    
    # NGO Verification fields
    is_verified_ngo = db.Column(db.Boolean, default=False)
    ngo_verification_status = db.Column(db.String(20), default='none')  # none, pending, approved, rejected
    ngo_document_url = db.Column(db.String(500))  # Document upload path
    ngo_verification_notes = db.Column(db.Text)
    ngo_verified_at = db.Column(db.DateTime)
    ngo_verified_by = db.Column(db.String(100))  # Admin who verified
    
    # Location fields (existing but may be null)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    address = db.Column(db.String(300))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    donated_foods = db.relationship('FoodListing', foreign_keys='FoodListing.donor_id', backref='donor', lazy=True)
    reserved_foods = db.relationship('FoodListing', foreign_keys='FoodListing.recipient_id', backref='recipient', lazy=True)
    role_history = db.relationship('RoleHistory', backref='user', lazy=True, order_by='RoleHistory.timestamp.desc()')
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    @property
    def role_display_name(self):
        """Get user-friendly role name"""
        from role_policy import RoleType
        try:
            role_enum = next((r for r in RoleType if r.value == self.role), None)
            return role_enum.display_name if role_enum else self.role.replace('_', ' ').title()
        except:
            return self.role.replace('_', ' ').title()
    
    @property
    def can_access_ngo_roles(self):
        """Check if user can access NGO-related roles"""
        return self.is_verified_ngo or self.ngo_verification_status == 'approved'
    
    def get_recent_role_switches(self, hours=24):
        """Get role switches within specified hours"""
        cutoff = datetime.utcnow().replace(tzinfo=timezone.utc) - datetime.timedelta(hours=hours)
        return [h for h in self.role_history if h.timestamp > cutoff]


class RoleHistory(db.Model):
    """Track all role switching activity for transparency and security"""
    __tablename__ = 'role_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Role transition details
    from_role = db.Column(db.String(30), nullable=False)
    to_role = db.Column(db.String(30), nullable=False)
    transition_reason = db.Column(db.String(500))  # Optional user-provided reason
    
    # Technical details
    ip_address = db.Column(db.String(45))  # IPv6 compatible
    user_agent = db.Column(db.String(500))
    session_id = db.Column(db.String(255))
    
    # Policy enforcement
    policy_result = db.Column(db.String(20))  # allowed, warning, blocked
    policy_message = db.Column(db.Text)
    warning_acknowledged = db.Column(db.Boolean, default=False)
    
    # Audit trail
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    success = db.Column(db.Boolean, default=True)
    error_message = db.Column(db.Text)
    
    # Geographic context
    location_context = db.Column(db.String(200))  # City, country if available
    
    def __repr__(self):
        return f'<RoleHistory {self.user_id}: {self.from_role} → {self.to_role}>'
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'from_role': self.from_role,
            'to_role': self.to_role,
            'timestamp': self.timestamp.isoformat() + 'Z',
            'success': self.success,
            'policy_result': self.policy_result,
            'policy_message': self.policy_message,
            'ip_address': self.ip_address,
            'location_context': self.location_context
        }


class NGOVerification(db.Model):
    """Manage NGO verification process"""
    __tablename__ = 'ngo_verifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Organization details
    organization_name = db.Column(db.String(200), nullable=False)
    organization_type = db.Column(db.String(100))  # charity, food_bank, community_group, etc.
    registration_number = db.Column(db.String(100))
    registration_country = db.Column(db.String(100))
    
    # Contact information
    official_email = db.Column(db.String(120))
    phone_number = db.Column(db.String(20))
    website_url = db.Column(db.String(500))
    address = db.Column(db.Text)
    
    # Verification documents
    document_type = db.Column(db.String(100))  # registration_cert, tax_exempt, etc.
    document_url = db.Column(db.String(500))  # File storage path
    document_filename = db.Column(db.String(255))
    document_size = db.Column(db.Integer)
    document_uploaded_at = db.Column(db.DateTime)
    
    # Verification status
    status = db.Column(db.String(20), default='pending')  # pending, under_review, approved, rejected
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime)
    reviewed_by = db.Column(db.String(100))  # Admin username
    
    # Review notes
    admin_notes = db.Column(db.Text)
    rejection_reason = db.Column(db.Text)
    approval_notes = db.Column(db.Text)
    
    # Verification validity
    expires_at = db.Column(db.DateTime)  # Optional expiration for re-verification
    
    user = db.relationship('User', backref='ngo_verifications')
    
    def __repr__(self):
        return f'<NGOVerification {self.organization_name} - {self.status}>'


class FoodListing(db.Model):
    """Enhanced food listing with audit trail"""
    __tablename__ = 'food_listings'
    
    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.String(50), nullable=False)
    expiry_time = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    
    # Location coordinates (optional)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    
    # Recipient and status
    recipient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    status = db.Column(db.String(20), default='Available')  # 'Available', 'Reserved', 'Feeded'
    
    # Blockchain integration
    block_hash = db.Column(db.String(64), nullable=True)
    
    # Enhanced audit trail
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    reserved_at = db.Column(db.DateTime)
    feeded_at = db.Column(db.DateTime)
    
    # Role context - track what role user was in when they made the listing
    donor_role_at_creation = db.Column(db.String(30))
    recipient_role_at_reservation = db.Column(db.String(30))
    
    def __repr__(self):
        return f'<FoodListing {self.item_name}>'


class BlockchainRecord(db.Model):
    """Blockchain records - keeping existing structure"""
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
    """Recipe cache - keeping existing structure"""
    __tablename__ = 'recipes_cache'
    
    id = db.Column(db.Integer, primary_key=True)
    ingredients_text = db.Column(db.Text, nullable=False)
    recipe_json = db.Column(db.Text, nullable=False)  # JSON string
    similarity_score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<RecipeCache {self.id}>'


class AuditLog(db.Model):
    """General audit log for important system actions"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Who performed the action
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    admin_user = db.Column(db.String(100))  # For admin actions
    
    # What action was performed
    action_type = db.Column(db.String(50), nullable=False)  # role_switch, ngo_verification, food_donation, etc.
    action_description = db.Column(db.Text)
    
    # Context
    resource_type = db.Column(db.String(50))  # user, food_listing, ngo_verification
    resource_id = db.Column(db.Integer)
    
    # Technical details
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    
    # Result
    success = db.Column(db.Boolean, default=True)
    error_message = db.Column(db.Text)
    
    # Metadata
    metadata = db.Column(db.Text)  # JSON string for additional context
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='audit_logs')
    
    def __repr__(self):
        return f'<AuditLog {self.action_type}>'


# Event listeners for automatic audit logging
@event.listens_for(User, 'before_update')
def log_role_change(mapper, connection, target):
    """Automatically log role changes"""
    if hasattr(target, '_original_role') and target._original_role != target.role:
        # This will be picked up by the application layer to create RoleHistory record
        target._role_changed = True
        target._old_role = target._original_role


@event.listens_for(User, 'load')
def store_original_role(target, context):
    """Store original role for comparison"""
    target._original_role = target.role


@event.listens_for(FoodListing, 'before_insert')
def set_donor_role_context(mapper, connection, target):
    """Record what role the donor was in when creating the listing"""
    # This will be set by the application layer
    if hasattr(target, '_current_user_role'):
        target.donor_role_at_creation = target._current_user_role


@event.listens_for(FoodListing, 'before_update')
def set_recipient_role_context(mapper, connection, target):
    """Record what role the recipient was in when reserving"""
    if hasattr(target, '_current_user_role') and target.recipient_id and not target.recipient_role_at_reservation:
        target.recipient_role_at_reservation = target._current_user_role
        if target.status == 'Reserved':
            target.reserved_at = datetime.utcnow()
        elif target.status == 'Feeded':
            target.feeded_at = datetime.utcnow()


def create_enhanced_tables(app):
    """Create all tables including new ones for role switching"""
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Add any default data if needed
        print("✅ Enhanced database tables created successfully!")
        
        # Print table summary
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"📊 Total tables: {len(tables)}")
        for table in sorted(tables):
            print(f"   - {table}")


def migrate_existing_data(app):
    """Migrate existing user data to new schema"""
    with app.app_context():
        users = User.query.all()
        for user in users:
            # Set default values for new fields
            if not user.current_role_since:
                user.current_role_since = user.created_at or datetime.utcnow()
            
            if not user.role_switch_count:
                user.role_switch_count = 0
            
            # Convert legacy roles to new format if needed
            if user.role == 'donor':
                user.role = 'donor_individual'
            elif user.role == 'recipient':
                user.role = 'recipient_individual'
            elif not user.role:
                user.role = 'home_user'
        
        try:
            db.session.commit()
            print("✅ Successfully migrated existing user data")
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error migrating data: {e}")