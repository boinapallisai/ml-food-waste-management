#!/usr/bin/env python3
"""
Seed Indian-style sample data for demo/presentation.
Creates sample users and food listings with Indian dishes and locations.

Run: python seed_indian_sample_data.py
"""
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
from app import app, create_tables
from models import db, User, FoodListing

SAMPLE_USERS = [
    { 'name': 'Annapurna Restaurant', 'email': 'annapurna@demo.in', 'password': 'password123', 'role': 'donor_restaurant' },
    { 'name': 'Mumbai Tiffin Center', 'email': 'tiffin@mumbai.in', 'password': 'password123', 'role': 'donor_individual' },
    { 'name': 'Seva Foundation', 'email': 'seva@ngo.in', 'password': 'password123', 'role': 'recipient_ngo' },
    { 'name': 'Ravi Kumar', 'email': 'ravi@demo.in', 'password': 'password123', 'role': 'recipient_individual' },
]

SAMPLE_FOOD = [
    { 'donor_email': 'annapurna@demo.in', 'item_name': 'Vegetable Biryani', 'quantity': '10 portions', 'expiry_time': 'Today 8 PM', 'location': 'Basavanagudi, Bengaluru' },
    { 'donor_email': 'annapurna@demo.in', 'item_name': 'Chapati (Roti)', 'quantity': '50 pieces', 'expiry_time': 'Today 9 PM', 'location': 'Basavanagudi, Bengaluru' },
    { 'donor_email': 'tiffin@mumbai.in', 'item_name': 'Idli & Sambar', 'quantity': '20 plates', 'expiry_time': 'Today 7 PM', 'location': 'Dadar, Mumbai' },
    { 'donor_email': 'tiffin@mumbai.in', 'item_name': 'Pav Bhaji', 'quantity': '8 plates', 'expiry_time': 'Today 9 PM', 'location': 'Dadar, Mumbai' },
    { 'donor_email': 'annapurna@demo.in', 'item_name': 'Curd Rice', 'quantity': '12 bowls', 'expiry_time': 'Tomorrow', 'location': 'Basavanagudi, Bengaluru' },
]

def get_or_create_user(name, email, password, role):
    user = User.query.filter_by(email=email).first()
    if user:
        # Update role if different
        if user.role != role:
            user.role = role
        return user
    user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password),
        role=role
    )
    db.session.add(user)
    db.session.flush()
    return user


def seed():
    create_tables()
    with app.app_context():
        created_users = {}
        for u in SAMPLE_USERS:
            user = get_or_create_user(u['name'], u['email'], u['password'], u['role'])
            created_users[u['email']] = user
        db.session.commit()

        created = 0
        for f in SAMPLE_FOOD:
            donor = created_users.get(f['donor_email'])
            if not donor:
                continue
            listing = FoodListing(
                donor_id=donor.id,
                item_name=f['item_name'],
                quantity=f['quantity'],
                expiry_time=f['expiry_time'],
                location=f['location'],
                status='Available'
            )
            db.session.add(listing)
            created += 1

        db.session.commit()
        print(f"✅ Seeded {len(created_users)} users and {created} food listings.")
        print("Sample logins:")
        for u in SAMPLE_USERS:
            print(f" - {u['email']} / {u['password']} ({u['role']})")

if __name__ == '__main__':
    with app.app_context():
        seed()
