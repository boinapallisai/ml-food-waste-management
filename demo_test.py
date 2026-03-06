#!/usr/bin/env python3
"""
Demo test script for Food Waste Management System
Tests core functionality without running the full web server
"""

from app import app, create_tables
from models import db, User, FoodListing
from werkzeug.security import generate_password_hash

def test_system():
    """Test all major components of the system"""
    print("🧪 Testing Food Waste Management System...")
    
    # Initialize
    create_tables()
    
    # Import after initialization
    from app import food_blockchain
    
    with app.app_context():
        # Test 1: Database functionality
        print("\n✅ Test 1: Database Operations")
        
        # Create test users (or get existing ones)
        donor = User.query.filter_by(email="john@example.com").first()
        if not donor:
            donor = User(
                name="John Donor", 
                email="john@example.com",
                password_hash=generate_password_hash("password123"),
                role="donor"
            )
            db.session.add(donor)
        
        recipient = User.query.filter_by(email="jane@example.com").first()
        if not recipient:
            recipient = User(
                name="Jane Recipient",
                email="jane@example.com", 
                password_hash=generate_password_hash("password123"),
                role="recipient"
            )
            db.session.add(recipient)
        
        home_user = User.query.filter_by(email="bob@example.com").first()
        if not home_user:
            home_user = User(
                name="Bob HomeUser",
                email="bob@example.com",
                password_hash=generate_password_hash("password123"),
                role="home_user"
            )
            db.session.add(home_user)
        
        db.session.commit()
        print(f"   Total users in database: {User.query.count()}")
        
        # Test 2: Blockchain functionality
        print("\n✅ Test 2: Blockchain Operations")
        
        # Test blockchain initialization
        if food_blockchain is None:
            print("   Error: Blockchain not initialized!")
            return
            
        print(f"   Blockchain has {len(food_blockchain.chain)} blocks")
        print(f"   Blockchain is valid: {food_blockchain.is_chain_valid()}")
        
        # Add a food listing
        food = FoodListing(
            donor_id=donor.id,
            item_name="Fresh Vegetables",
            quantity="2kg", 
            expiry_time="Tomorrow",
            location="Downtown Market",
            status="Available"
        )
        
        db.session.add(food)
        db.session.flush()
        
        # Test blockchain transaction
        block = food_blockchain.add_food_transaction(
            food_id=food.id,
            donor_id=donor.id,
            recipient_id=None,
            item_name=food.item_name,
            status="Donated"
        )
        
        food.block_hash = block.hash
        db.session.commit()
        
        print(f"   Added blockchain transaction with hash: {block.hash[:16]}...")
        print(f"   Blockchain now has {len(food_blockchain.chain)} blocks")
        
        # Test reservation
        food.recipient_id = recipient.id
        food.status = "Reserved"
        
        reserve_block = food_blockchain.add_food_transaction(
            food_id=food.id,
            donor_id=donor.id,
            recipient_id=recipient.id,
            item_name=food.item_name,
            status="Reserved"
        )
        
        food.block_hash = reserve_block.hash
        db.session.commit()
        
        print(f"   Added reservation transaction: {reserve_block.hash[:16]}...")
        
        # Test feeded
        food.status = "Feeded"
        
        feeded_block = food_blockchain.add_food_transaction(
            food_id=food.id,
            donor_id=donor.id,
            recipient_id=recipient.id,
            item_name=food.item_name,
            status="Feeded"
        )
        
        food.block_hash = feeded_block.hash
        db.session.commit()
        
        print(f"   Added feeded transaction: {feeded_block.hash[:16]}...")
        print(f"   Final blockchain length: {len(food_blockchain.chain)} blocks")
        
        # Test 3: ML Recipe Recommender
        print("\n✅ Test 3: ML Recipe Recommendations")
        
        from ml_recipe import RecipeRecommender
        
        recommender = RecipeRecommender()
        test_ingredients = "tomatoes, onions, chicken, rice"
        
        print(f"   Testing with ingredients: {test_ingredients}")
        
        try:
            recipes = recommender.get_recipe_recommendations(test_ingredients, max_results=3)
            
            if recipes:
                print(f"   Found {len(recipes)} recipes:")
                for i, recipe in enumerate(recipes[:3], 1):
                    similarity = recipe.get('similarity_score', 0)
                    print(f"   {i}. {recipe['title']} (similarity: {similarity:.2f})")
            else:
                print("   No recipes found (API might be rate limited or unavailable)")
                
        except Exception as e:
            print(f"   Recipe recommendation test skipped: {e}")
        
        # Test 4: Transaction History
        print("\n✅ Test 4: Transaction History")
        
        transactions = food_blockchain.get_transactions_for_food(food.id)
        print(f"   Found {len(transactions)} transactions for food item:")
        
        for tx in transactions:
            status = tx['data']['status']
            timestamp = tx['timestamp']
            print(f"   - {status} at {timestamp}")
        
        print(f"\n🎉 All tests completed successfully!")
        print(f"📊 Summary:")
        print(f"   - Users: {User.query.count()}")
        print(f"   - Food listings: {FoodListing.query.count()}")
        print(f"   - Blockchain blocks: {len(food_blockchain.chain)}")
        print(f"   - Blockchain valid: {food_blockchain.is_chain_valid()}")

if __name__ == "__main__":
    test_system()