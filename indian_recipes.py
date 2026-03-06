#!/usr/bin/env python3
"""
Indian Recipes Database
Comprehensive collection of Indian recipes with ingredients and instructions
"""

INDIAN_RECIPES = [
    {
        "id": "indian_001",
        "title": "Vegetable Biryani",
        "category": "Rice",
        "region": "Hyderabad",
        "prep_time": 45,
        "cook_time": 60,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "basmati rice", "mixed vegetables", "onions", "tomatoes", "ginger", "garlic",
            "green chilies", "mint leaves", "coriander leaves", "yogurt", "ghee",
            "cumin seeds", "bay leaves", "cinnamon", "cardamom", "cloves",
            "biryani masala", "saffron", "milk", "salt"
        ],
        "instructions": "1. Soak basmati rice for 30 minutes. 2. Heat ghee, add whole spices. 3. Add onions, cook until golden. 4. Add ginger-garlic paste, green chilies. 5. Add vegetables, cook for 5 minutes. 6. Add tomatoes, yogurt, and spices. 7. Cook vegetables until tender. 8. Boil rice with whole spices until 70% done. 9. Layer rice and vegetables. 10. Add saffron soaked in warm milk. 11. Cover and cook on dum for 45 minutes.",
        "image": "https://via.placeholder.com/300x200?text=Vegetable+Biryani"
    },
    {
        "id": "indian_002", 
        "title": "Butter Chicken (Murgh Makhani)",
        "category": "Chicken",
        "region": "Punjab",
        "prep_time": 30,
        "cook_time": 45,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "chicken", "butter", "onions", "tomatoes", "ginger", "garlic",
            "green chilies", "cashews", "cream", "yogurt", "garam masala",
            "red chili powder", "turmeric", "coriander powder", "cumin powder",
            "kasuri methi", "sugar", "salt"
        ],
        "instructions": "1. Marinate chicken in yogurt and spices for 2 hours. 2. Grill or pan-fry chicken pieces. 3. Blend tomatoes, cashews, ginger-garlic into smooth paste. 4. Heat butter, add onions, cook until golden. 5. Add tomato-cashew paste, cook for 10 minutes. 6. Add spices, cook for 2 minutes. 7. Add grilled chicken, simmer for 15 minutes. 8. Add cream and kasuri methi. 9. Adjust seasoning and consistency. 10. Garnish with butter and serve hot.",
        "image": "https://via.placeholder.com/300x200?text=Butter+Chicken"
    },
    {
        "id": "indian_003",
        "title": "Dal Tadka",
        "category": "Lentils",
        "region": "North India",
        "prep_time": 15,
        "cook_time": 30,
        "servings": 4,
        "difficulty": "Easy",
        "ingredients": [
            "yellow dal", "onions", "tomatoes", "ginger", "garlic", "green chilies",
            "turmeric", "red chili powder", "cumin seeds", "mustard seeds",
            "asafoetida", "coriander leaves", "ghee", "salt"
        ],
        "instructions": "1. Wash and soak dal for 15 minutes. 2. Pressure cook dal with turmeric and salt. 3. Heat ghee in pan, add cumin and mustard seeds. 4. Add asafoetida, ginger-garlic paste. 5. Add onions, cook until translucent. 6. Add tomatoes, cook until soft. 7. Add spices, cook for 2 minutes. 8. Add cooked dal, mix well. 9. Simmer for 10 minutes. 10. Garnish with coriander leaves.",
        "image": "https://via.placeholder.com/300x200?text=Dal+Tadka"
    },
    {
        "id": "indian_004",
        "title": "Aloo Gobi",
        "category": "Vegetable",
        "region": "Punjab",
        "prep_time": 20,
        "cook_time": 25,
        "servings": 4,
        "difficulty": "Easy",
        "ingredients": [
            "potatoes", "cauliflower", "onions", "tomatoes", "ginger", "garlic",
            "green chilies", "turmeric", "red chili powder", "coriander powder",
            "garam masala", "cumin seeds", "coriander leaves", "oil", "salt"
        ],
        "instructions": "1. Cut potatoes and cauliflower into medium pieces. 2. Heat oil, add cumin seeds. 3. Add ginger-garlic paste and green chilies. 4. Add onions, cook until golden. 5. Add tomatoes, cook until soft. 6. Add all spices, cook for 2 minutes. 7. Add potatoes, mix well. 8. Add cauliflower, mix gently. 9. Cover and cook for 15-20 minutes. 10. Garnish with coriander leaves.",
        "image": "https://via.placeholder.com/300x200?text=Aloo+Gobi"
    },
    {
        "id": "indian_005",
        "title": "Chole Bhature",
        "category": "Chickpeas",
        "region": "Punjab",
        "prep_time": 240,
        "cook_time": 45,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "chickpeas", "flour", "yogurt", "onions", "tomatoes", "ginger", "garlic",
            "green chilies", "tea bags", "baking soda", "cumin seeds", "coriander seeds",
            "red chili powder", "turmeric", "garam masala", "amchur", "oil", "salt"
        ],
        "instructions": "1. Soak chickpeas overnight. 2. Boil chickpeas with tea bags and salt. 3. Make dough for bhature with flour, yogurt, and baking soda. 4. Heat oil, add cumin seeds. 5. Add ginger-garlic paste. 6. Add onions, cook until golden. 7. Add tomatoes and spices. 8. Add boiled chickpeas, simmer for 20 minutes. 9. Roll and deep fry bhature. 10. Serve hot with pickles and onions.",
        "image": "https://via.placeholder.com/300x200?text=Chole+Bhature"
    },
    {
        "id": "indian_006",
        "title": "Masala Dosa",
        "category": "South Indian",
        "region": "Karnataka",
        "prep_time": 480,
        "cook_time": 30,
        "servings": 4,
        "difficulty": "Hard",
        "ingredients": [
            "rice", "urad dal", "fenugreek seeds", "potatoes", "onions", "ginger",
            "green chilies", "mustard seeds", "curry leaves", "turmeric",
            "asafoetida", "coriander leaves", "oil", "salt"
        ],
        "instructions": "1. Soak rice and urad dal separately for 4 hours. 2. Grind into smooth batter. 3. Ferment batter overnight. 4. For filling: boil and mash potatoes. 5. Heat oil, add mustard seeds and curry leaves. 6. Add onions, ginger, green chilies. 7. Add mashed potatoes, turmeric, salt. 8. Heat dosa pan, spread batter thin. 9. Add potato filling, fold dosa. 10. Serve with sambar and chutney.",
        "image": "https://via.placeholder.com/300x200?text=Masala+Dosa"
    },
    {
        "id": "indian_007",
        "title": "Palak Paneer",
        "category": "Paneer",
        "region": "North India",
        "prep_time": 25,
        "cook_time": 20,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "paneer", "spinach", "onions", "tomatoes", "ginger", "garlic",
            "green chilies", "cream", "garam masala", "red chili powder",
            "turmeric", "coriander powder", "cumin seeds", "ghee", "salt"
        ],
        "instructions": "1. Blanch spinach leaves in boiling water. 2. Blend blanched spinach into smooth puree. 3. Cut paneer into cubes. 4. Heat ghee, lightly fry paneer cubes. 5. In same pan, add cumin seeds. 6. Add ginger-garlic paste. 7. Add onions, cook until golden. 8. Add tomatoes, cook until soft. 9. Add spices and spinach puree. 10. Add paneer and cream, simmer for 5 minutes.",
        "image": "https://via.placeholder.com/300x200?text=Palak+Paneer"
    },
    {
        "id": "indian_008",
        "title": "Sambar",
        "category": "South Indian",
        "region": "Tamil Nadu",
        "prep_time": 20,
        "cook_time": 30,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "toor dal", "drumsticks", "okra", "brinjal", "tomatoes", "onions",
            "tamarind", "sambar powder", "turmeric", "asafoetida", "mustard seeds",
            "cumin seeds", "fenugreek seeds", "curry leaves", "red chilies",
            "coriander leaves", "oil", "salt"
        ],
        "instructions": "1. Cook toor dal with turmeric until soft. 2. Soak tamarind and extract juice. 3. Cut vegetables into pieces. 4. Heat oil, add mustard seeds, cumin seeds. 5. Add curry leaves, red chilies, asafoetida. 6. Add onions, cook until soft. 7. Add vegetables, cook for 10 minutes. 8. Add tamarind juice, sambar powder. 9. Add cooked dal, simmer for 15 minutes. 10. Garnish with coriander leaves.",
        "image": "https://via.placeholder.com/300x200?text=Sambar"
    },
    {
        "id": "indian_009",
        "title": "Rajma",
        "category": "Kidney Beans",
        "region": "Kashmir",
        "prep_time": 480,
        "cook_time": 45,
        "servings": 4,
        "difficulty": "Easy",
        "ingredients": [
            "kidney beans", "onions", "tomatoes", "ginger", "garlic", "green chilies",
            "bay leaves", "cumin seeds", "red chili powder", "turmeric",
            "coriander powder", "garam masala", "kasuri methi", "oil", "salt"
        ],
        "instructions": "1. Soak kidney beans overnight. 2. Pressure cook beans until soft. 3. Heat oil, add cumin seeds and bay leaves. 4. Add ginger-garlic paste. 5. Add onions, cook until golden. 6. Add tomatoes, cook until soft. 7. Add all spices, cook for 2 minutes. 8. Add cooked beans with water. 9. Simmer for 20 minutes. 10. Garnish with kasuri methi and coriander.",
        "image": "https://via.placeholder.com/300x200?text=Rajma"
    },
    {
        "id": "indian_010",
        "title": "Fish Curry",
        "category": "Fish",
        "region": "Kerala",
        "prep_time": 20,
        "cook_time": 25,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "fish", "coconut milk", "onions", "tomatoes", "ginger", "garlic",
            "green chilies", "curry leaves", "mustard seeds", "fenugreek seeds",
            "turmeric", "red chili powder", "coriander powder", "tamarind",
            "coconut oil", "salt"
        ],
        "instructions": "1. Cut fish into pieces, marinate with turmeric and salt. 2. Heat coconut oil, fry fish lightly. 3. In same oil, add mustard seeds and fenugreek seeds. 4. Add curry leaves, ginger-garlic paste. 5. Add onions, cook until soft. 6. Add tomatoes, cook until soft. 7. Add spices and tamarind water. 8. Add coconut milk, bring to boil. 9. Add fried fish, simmer for 10 minutes. 10. Garnish with curry leaves.",
        "image": "https://via.placeholder.com/300x200?text=Fish+Curry"
    },
    {
        "id": "indian_011",
        "title": "Poha",
        "category": "Breakfast",
        "region": "Maharashtra",
        "prep_time": 10,
        "cook_time": 15,
        "servings": 4,
        "difficulty": "Easy",
        "ingredients": [
            "flattened rice", "onions", "potatoes", "green chilies", "ginger",
            "curry leaves", "mustard seeds", "cumin seeds", "turmeric",
            "peanuts", "coriander leaves", "lemon juice", "oil", "salt"
        ],
        "instructions": "1. Wash and drain flattened rice. 2. Heat oil, add mustard seeds and cumin seeds. 3. Add curry leaves, green chilies, ginger. 4. Add onions, cook until soft. 5. Add potatoes, cook until tender. 6. Add turmeric, mix well. 7. Add flattened rice, mix gently. 8. Add salt and lemon juice. 9. Cook for 5 minutes. 10. Garnish with coriander leaves and peanuts.",
        "image": "https://via.placeholder.com/300x200?text=Poha"
    },
    {
        "id": "indian_012",
        "title": "Idli Sambar",
        "category": "South Indian",
        "region": "Tamil Nadu",
        "prep_time": 480,
        "cook_time": 30,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "rice", "urad dal", "fenugreek seeds", "toor dal", "vegetables",
            "tamarind", "sambar powder", "turmeric", "asafoetida", "mustard seeds",
            "curry leaves", "coriander leaves", "oil", "salt"
        ],
        "instructions": "1. Soak rice and urad dal separately for 4 hours. 2. Grind into smooth batter. 3. Ferment batter overnight. 4. Steam idlis in idli maker. 5. For sambar: cook toor dal until soft. 6. Extract tamarind juice. 7. Heat oil, add mustard seeds. 8. Add vegetables, cook until tender. 9. Add tamarind juice, sambar powder, dal. 10. Simmer for 15 minutes, serve with idlis.",
        "image": "https://via.placeholder.com/300x200?text=Idli+Sambar"
    },
    {
        "id": "indian_013",
        "title": "Chicken Tikka Masala",
        "category": "Chicken",
        "region": "Punjab",
        "prep_time": 120,
        "cook_time": 30,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "chicken", "yogurt", "ginger", "garlic", "red chili powder", "garam masala",
            "onions", "tomatoes", "cream", "cashews", "butter", "cumin seeds",
            "coriander powder", "turmeric", "kasuri methi", "oil", "salt"
        ],
        "instructions": "1. Marinate chicken in yogurt and spices for 2 hours. 2. Grill chicken until cooked. 3. Blend tomatoes and cashews into paste. 4. Heat butter, add cumin seeds. 5. Add ginger-garlic paste. 6. Add onions, cook until golden. 7. Add tomato-cashew paste, cook for 10 minutes. 8. Add spices, cook for 2 minutes. 9. Add grilled chicken and cream. 10. Garnish with kasuri methi.",
        "image": "https://via.placeholder.com/300x200?text=Chicken+Tikka+Masala"
    },
    {
        "id": "indian_014",
        "title": "Upma",
        "category": "Breakfast",
        "region": "South India",
        "prep_time": 10,
        "cook_time": 20,
        "servings": 4,
        "difficulty": "Easy",
        "ingredients": [
            "semolina", "onions", "ginger", "green chilies", "curry leaves",
            "mustard seeds", "cumin seeds", "urad dal", "chana dal",
            "cashews", "coriander leaves", "lemon juice", "ghee", "salt"
        ],
        "instructions": "1. Dry roast semolina until aromatic. 2. Heat ghee, add mustard seeds and cumin seeds. 3. Add urad dal, chana dal, cashews. 4. Add curry leaves, ginger, green chilies. 5. Add onions, cook until soft. 6. Add water, bring to boil. 7. Add salt and roasted semolina gradually. 8. Cook until water is absorbed. 9. Add lemon juice. 10. Garnish with coriander leaves.",
        "image": "https://via.placeholder.com/300x200?text=Upma"
    },
    {
        "id": "indian_015",
        "title": "Bhindi Masala",
        "category": "Vegetable",
        "region": "North India",
        "prep_time": 15,
        "cook_time": 25,
        "servings": 4,
        "difficulty": "Easy",
        "ingredients": [
            "okra", "onions", "tomatoes", "ginger", "garlic", "green chilies",
            "turmeric", "red chili powder", "coriander powder", "garam masala",
            "amchur", "cumin seeds", "coriander leaves", "oil", "salt"
        ],
        "instructions": "1. Wash and cut okra into pieces. 2. Heat oil, fry okra until crisp. 3. Remove okra, set aside. 4. In same oil, add cumin seeds. 5. Add ginger-garlic paste. 6. Add onions, cook until golden. 7. Add tomatoes, cook until soft. 8. Add all spices, cook for 2 minutes. 9. Add fried okra, mix gently. 10. Cook for 5 minutes, garnish with coriander.",
        "image": "https://via.placeholder.com/300x200?text=Bhindi+Masala"
    },
    {
        "id": "indian_016",
        "title": "Mutton Curry",
        "category": "Mutton",
        "region": "South India",
        "prep_time": 30,
        "cook_time": 90,
        "servings": 4,
        "difficulty": "Hard",
        "ingredients": [
            "mutton", "onions", "tomatoes", "ginger", "garlic", "green chilies",
            "coconut", "red chilies", "coriander seeds", "cumin seeds",
            "fennel seeds", "cinnamon", "cardamom", "cloves", "curry leaves",
            "turmeric", "oil", "salt"
        ],
        "instructions": "1. Cut mutton into pieces. 2. Dry roast and grind spices into powder. 3. Heat oil, fry mutton until browned. 4. Add onions, cook until golden. 5. Add ginger-garlic paste. 6. Add tomatoes, cook until soft. 7. Add ground spice powder. 8. Add coconut paste and curry leaves. 9. Add water, pressure cook for 45 minutes. 10. Simmer until thick gravy forms.",
        "image": "https://via.placeholder.com/300x200?text=Mutton+Curry"
    },
    {
        "id": "indian_017",
        "title": "Pani Puri",
        "category": "Street Food",
        "region": "Maharashtra",
        "prep_time": 45,
        "cook_time": 20,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "puri shells", "potatoes", "chickpeas", "onions", "coriander leaves",
            "mint leaves", "green chilies", "ginger", "tamarind", "jaggery",
            "black salt", "cumin powder", "chaat masala", "sev", "salt"
        ],
        "instructions": "1. Boil and mash potatoes. 2. Boil chickpeas until soft. 3. Blend mint, coriander, green chilies for green chutney. 4. Soak tamarind, extract juice, add jaggery. 5. Mix tamarind water with spices for pani. 6. Fill puris with potato-chickpea mixture. 7. Add chopped onions. 8. Dip in flavored water (pani). 9. Top with sev and chutneys. 10. Serve immediately.",
        "image": "https://via.placeholder.com/300x200?text=Pani+Puri"
    },
    {
        "id": "indian_018",
        "title": "Tandoori Chicken",
        "category": "Chicken",
        "region": "Punjab",
        "prep_time": 240,
        "cook_time": 30,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "chicken", "yogurt", "ginger", "garlic", "red chili powder",
            "tandoori masala", "garam masala", "turmeric", "lemon juice",
            "onions", "mint leaves", "butter", "oil", "salt"
        ],
        "instructions": "1. Make deep cuts in chicken pieces. 2. Marinate chicken in yogurt and spices for 4 hours. 3. Preheat oven to 220°C. 4. Thread chicken on skewers. 5. Brush with oil and butter. 6. Roast for 15-20 minutes, turning occasionally. 7. Baste with butter. 8. Cook until charred and cooked through. 9. Garnish with onion rings and mint. 10. Serve with naan and chutney.",
        "image": "https://via.placeholder.com/300x200?text=Tandoori+Chicken"
    },
    {
        "id": "indian_019",
        "title": "Rasam",
        "category": "South Indian",
        "region": "Tamil Nadu",
        "prep_time": 15,
        "cook_time": 25,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "toor dal", "tomatoes", "tamarind", "rasam powder", "turmeric",
            "asafoetida", "mustard seeds", "cumin seeds", "fenugreek seeds",
            "curry leaves", "red chilies", "coriander leaves", "ghee", "salt"
        ],
        "instructions": "1. Cook toor dal until soft, mash well. 2. Soak tamarind, extract thick juice. 3. Heat ghee, add mustard seeds, cumin seeds. 4. Add fenugreek seeds, curry leaves, red chilies. 5. Add asafoetida, tomatoes. 6. Cook tomatoes until soft. 7. Add tamarind juice, rasam powder. 8. Add cooked dal, turmeric. 9. Boil for 10 minutes until frothy. 10. Garnish with coriander leaves.",
        "image": "https://via.placeholder.com/300x200?text=Rasam"
    },
    {
        "id": "indian_020",
        "title": "Gulab Jamun",
        "category": "Dessert",
        "region": "North India",
        "prep_time": 30,
        "cook_time": 45,
        "servings": 4,
        "difficulty": "Medium",
        "ingredients": [
            "milk powder", "flour", "ghee", "milk", "sugar", "water",
            "cardamom", "rose water", "saffron", "pistachios", "almonds"
        ],
        "instructions": "1. Mix milk powder, flour, and ghee. 2. Add milk gradually to make soft dough. 3. Make small balls from dough. 4. Heat ghee for deep frying. 5. Fry balls on low heat until golden brown. 6. Make sugar syrup with cardamom and rose water. 7. Soak hot jamuns in warm syrup. 8. Let them absorb syrup for 2 hours. 9. Garnish with nuts. 10. Serve warm or at room temperature.",
        "image": "https://via.placeholder.com/300x200?text=Gulab+Jamun"
    }
]

def get_indian_recipes():
    """Return all Indian recipes"""
    return INDIAN_RECIPES

def search_indian_recipes_by_ingredients(ingredients_text):
    """Search Indian recipes based on ingredients"""
    ingredients_words = set(ingredients_text.lower().split())
    
    matching_recipes = []
    for recipe in INDIAN_RECIPES:
        recipe_ingredients = set(' '.join(recipe['ingredients']).lower().split())
        
        # Calculate matching ingredients
        common_ingredients = ingredients_words.intersection(recipe_ingredients)
        if common_ingredients:
            match_score = len(common_ingredients) / len(recipe_ingredients)
            
            recipe_copy = recipe.copy()
            recipe_copy['similarity_score'] = match_score
            recipe_copy['matching_ingredients'] = list(common_ingredients)
            recipe_copy['ingredients_text'] = ' '.join(recipe['ingredients'])
            
            matching_recipes.append(recipe_copy)
    
    # Sort by similarity score
    matching_recipes.sort(key=lambda x: x['similarity_score'], reverse=True)
    return matching_recipes

def get_recipes_by_region(region):
    """Get recipes by specific Indian region"""
    return [recipe for recipe in INDIAN_RECIPES if recipe['region'].lower() == region.lower()]

def get_recipes_by_category(category):
    """Get recipes by category (e.g., Vegetable, Chicken, etc.)"""
    return [recipe for recipe in INDIAN_RECIPES if recipe['category'].lower() == category.lower()]

def get_vegetarian_recipes():
    """Get all vegetarian recipes"""
    veg_categories = ['vegetable', 'rice', 'lentils', 'breakfast', 'dessert', 'south indian', 'paneer', 'chickpeas', 'kidney beans']
    return [recipe for recipe in INDIAN_RECIPES if recipe['category'].lower() in veg_categories]

def get_quick_recipes(max_time=30):
    """Get recipes that can be prepared quickly"""
    return [recipe for recipe in INDIAN_RECIPES if recipe['prep_time'] + recipe['cook_time'] <= max_time]