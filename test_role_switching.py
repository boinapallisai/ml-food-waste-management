#!/usr/bin/env python3
"""
Test script for role switching functionality
"""

from app import app, create_tables
from models import db, User
from werkzeug.security import generate_password_hash

def test_role_switching():
    """Test the role switching functionality"""
    print("🧪 Testing Role Switching Functionality...")
    print("=" * 50)
    
    # Initialize
    create_tables()
    
    with app.app_context():
        # Create or get test user
        test_user = User.query.filter_by(email="test@roleswitching.com").first()
        if not test_user:
            test_user = User(
                name="Role Switcher",
                email="test@roleswitching.com",
                password_hash=generate_password_hash("password123"),
                role="donor"
            )
            db.session.add(test_user)
            db.session.commit()
            print(f"✅ Created test user: {test_user.name}")
        else:
            print(f"✅ Using existing test user: {test_user.name}")
        
        print(f"📊 Initial role: {test_user.role}")
        
        # Test role switching
        roles_to_test = ['recipient', 'home_user', 'donor']
        
        for new_role in roles_to_test:
            print(f"\n🔄 Switching role to: {new_role}")
            
            # Simulate role switch
            old_role = test_user.role
            test_user.role = new_role
            db.session.commit()
            
            # Verify the switch
            updated_user = User.query.get(test_user.id)
            
            if updated_user.role == new_role:
                print(f"✅ Role successfully changed from {old_role} to {new_role}")
            else:
                print(f"❌ Role switch failed! Expected {new_role}, got {updated_user.role}")
        
        print(f"\n📊 Final role: {test_user.role}")
        
        print("\n🎉 Role switching test completed!")
        print("=" * 50)
        print("\n💡 How to use role switching in the web app:")
        print("   1. Start the app with: python start_app.py")
        print("   2. Login to your account")
        print("   3. Look for the role dropdown in the top navigation")
        print("   4. Click on any role to switch instantly!")
        print("   5. Explore different perspectives on food waste management")
        
        print("\n🌟 Benefits of role switching:")
        print("   • See the platform from all user perspectives")
        print("   • Test donor-recipient interactions with one account")
        print("   • Experience the full food waste reduction workflow")
        print("   • Get recipe recommendations and also donate food")

if __name__ == "__main__":
    test_role_switching()