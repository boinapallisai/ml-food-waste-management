import hashlib
import json
from datetime import datetime
from models import db, BlockchainRecord

class Block:
    def __init__(self, index, data, prev_hash):
        self.index = index
        self.timestamp = datetime.utcnow()
        self.data = data
        self.prev_hash = prev_hash
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        """Calculate SHA-256 hash of the block"""
        block_string = json.dumps({
            'index': self.index,
            'timestamp': self.timestamp.isoformat(),
            'data': self.data,
            'prev_hash': self.prev_hash
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()

class Blockchain:
    def __init__(self):
        self.chain = []
        self.load_from_database()
        if not self.chain:
            self.create_genesis_block()
    
    def create_genesis_block(self):
        """Create the first block in the blockchain"""
        genesis_data = {
            'message': 'Genesis Block - Food Waste Management System',
            'timestamp': datetime.utcnow().isoformat()
        }
        genesis_block = Block(0, genesis_data, '0')
        self.chain.append(genesis_block)
        self.save_block_to_database(genesis_block)
    
    def get_latest_block(self):
        """Get the most recent block in the chain"""
        return self.chain[-1] if self.chain else None
    
    def add_block(self, data):
        """Add a new block to the blockchain"""
        latest_block = self.get_latest_block()
        new_index = latest_block.index + 1 if latest_block else 0
        prev_hash = latest_block.hash if latest_block else '0'
        
        new_block = Block(new_index, data, prev_hash)
        self.chain.append(new_block)
        self.save_block_to_database(new_block)
        return new_block
    
    def save_block_to_database(self, block):
        """Save block to database for persistence"""
        blockchain_record = BlockchainRecord(
            index=block.index,
            data=json.dumps(block.data),
            hash=block.hash,
            prev_hash=block.prev_hash,
            timestamp=block.timestamp
        )
        db.session.add(blockchain_record)
        db.session.commit()
    
    def load_from_database(self):
        """Load blockchain from database"""
        records = BlockchainRecord.query.order_by(BlockchainRecord.index).all()
        for record in records:
            # Reconstruct block from database record
            block = Block.__new__(Block)  # Create without calling __init__
            block.index = record.index
            block.data = json.loads(record.data)
            block.hash = record.hash
            block.prev_hash = record.prev_hash
            block.timestamp = record.timestamp
            self.chain.append(block)
    
    def is_chain_valid(self):
        """Verify the integrity of the blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Check if current block's hash is valid
            if current_block.hash != current_block.calculate_hash():
                return False
            
            # Check if current block points to the previous block
            if current_block.prev_hash != previous_block.hash:
                return False
        
        return True
    
    def add_food_transaction(self, food_id, donor_id, recipient_id, item_name, status):
        """Add a food-related transaction to the blockchain"""
        transaction_data = {
            'food_id': food_id,
            'donor_id': donor_id,
            'recipient_id': recipient_id,
            'item_name': item_name,
            'status': status,
            'timestamp': datetime.utcnow().isoformat(),
            'transaction_type': 'food_transaction'
        }
        return self.add_block(transaction_data)
    
    def get_transactions_for_food(self, food_id):
        """Get all blockchain transactions for a specific food item"""
        transactions = []
        for block in self.chain:
            if isinstance(block.data, dict) and block.data.get('food_id') == food_id:
                transactions.append({
                    'block_hash': block.hash,
                    'timestamp': block.timestamp,
                    'status': block.data.get('status'),
                    'data': block.data
                })
        return transactions

# Global blockchain instance - will be initialized in app.py
food_blockchain = None
