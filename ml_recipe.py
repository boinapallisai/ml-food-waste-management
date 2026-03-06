import requests
import json
import re
from models import db, RecipeCache
from indian_recipes import search_indian_recipes_by_ingredients, get_indian_recipes

# Try to import scikit-learn, fallback to simple implementation if not available
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not available, using simple similarity matching")

class RecipeRecommender:
    def __init__(self, api_key=None):
        self.api_key = api_key
        if SKLEARN_AVAILABLE:
            self.vectorizer = TfidfVectorizer(
                lowercase=True,
                token_pattern=r'\b[a-zA-Z]{2,}\b',  # Only words with 2+ characters
                stop_words='english'
            )
        else:
            self.vectorizer = None
    
    def clean_ingredients_text(self, text):
        """Clean and normalize ingredient text"""
        # Remove punctuation except spaces and commas
        text = re.sub(r'[^\w\s,]', '', text.lower())
        # Remove extra spaces
        text = ' '.join(text.split())
        return text
    
    def fetch_recipes_spoonacular(self, ingredients, number=20):
        """Fetch recipes from Spoonacular API"""
        if not self.api_key:
            return []
        
        url = "https://api.spoonacular.com/recipes/findByIngredients"
        params = {
            'ingredients': ingredients,
            'number': number,
            'apiKey': self.api_key,
            'ranking': 1,  # Minimize missing ingredients
            'ignorePantry': True
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            recipes = response.json()
            
            # Get detailed recipe information
            detailed_recipes = []
            for recipe in recipes[:10]:  # Limit to prevent API overuse
                recipe_id = recipe['id']
                detail_url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"
                detail_params = {'apiKey': self.api_key}
                
                detail_response = requests.get(detail_url, params=detail_params)
                if detail_response.status_code == 200:
                    detailed_recipe = detail_response.json()
                    
                    # Extract ingredients text for TF-IDF
                    ingredients_list = [ingredient['name'] for ingredient in detailed_recipe.get('extendedIngredients', [])]
                    ingredients_text = ' '.join(ingredients_list)
                    
                    detailed_recipes.append({
                        'id': detailed_recipe['id'],
                        'title': detailed_recipe['title'],
                        'image': detailed_recipe.get('image', ''),
                        'ingredients': ingredients_list,
                        'ingredients_text': self.clean_ingredients_text(ingredients_text),
                        'instructions': detailed_recipe.get('instructions', ''),
                        'readyInMinutes': detailed_recipe.get('readyInMinutes', 0),
                        'servings': detailed_recipe.get('servings', 1),
                        'sourceUrl': detailed_recipe.get('sourceUrl', '')
                    })
            
            return detailed_recipes
            
        except requests.RequestException as e:
            print(f"Error fetching from Spoonacular: {e}")
            return []
    
    def fetch_recipes_themealdb(self, ingredients):
        """Fetch recipes from TheMealDB API (free alternative)"""
        url = "https://www.themealdb.com/api/json/v1/1/search.php"
        
        # TheMealDB doesn't have ingredient-based search, so we'll search by meal name
        # using the first ingredient as a keyword
        ingredients_list = [ing.strip() for ing in ingredients.split(',')]
        if not ingredients_list:
            return []
        
        recipes = []
        
        # Try searching with each ingredient
        for ingredient in ingredients_list[:3]:  # Limit to first 3 ingredients
            try:
                response = requests.get(url, params={'s': ingredient})
                response.raise_for_status()
                data = response.json()
                
                if data['meals']:
                    for meal in data['meals'][:5]:  # Limit results
                        # Extract ingredients from the meal
                        meal_ingredients = []
                        for i in range(1, 21):  # TheMealDB has up to 20 ingredients
                            ingredient_key = f'strIngredient{i}'
                            measure_key = f'strMeasure{i}'
                            
                            if meal.get(ingredient_key) and meal.get(ingredient_key).strip():
                                ingredient_name = meal[ingredient_key].strip()
                                measure = meal.get(measure_key, '').strip()
                                meal_ingredients.append(ingredient_name)
                        
                        ingredients_text = ' '.join(meal_ingredients)
                        
                        recipes.append({
                            'id': meal['idMeal'],
                            'title': meal['strMeal'],
                            'image': meal.get('strMealThumb', ''),
                            'ingredients': meal_ingredients,
                            'ingredients_text': self.clean_ingredients_text(ingredients_text),
                            'instructions': meal.get('strInstructions', ''),
                            'category': meal.get('strCategory', ''),
                            'area': meal.get('strArea', ''),
                            'sourceUrl': meal.get('strSource', ''),
                            'youtube': meal.get('strYoutube', '')
                        })
                        
            except requests.RequestException as e:
                print(f"Error fetching from TheMealDB: {e}")
                continue
        
        # Remove duplicates based on title
        unique_recipes = []
        seen_titles = set()
        for recipe in recipes:
            if recipe['title'] not in seen_titles:
                unique_recipes.append(recipe)
                seen_titles.add(recipe['title'])
        
        return unique_recipes
    
    def simple_similarity_score(self, user_ingredients, recipe_ingredients):
        """Simple similarity calculation based on common words"""
        user_words = set(self.clean_ingredients_text(user_ingredients).split())
        recipe_words = set(self.clean_ingredients_text(recipe_ingredients).split())
        
        if not user_words or not recipe_words:
            return 0.0
        
        # Calculate Jaccard similarity (intersection over union)
        intersection = len(user_words.intersection(recipe_words))
        union = len(user_words.union(recipe_words))
        
        return intersection / union if union > 0 else 0.0
    
    def calculate_similarity_scores(self, user_ingredients, recipes):
        """Calculate similarity scores using TF-IDF or simple method"""
        if not recipes:
            return []
        
        if SKLEARN_AVAILABLE and self.vectorizer is not None:
            # Use TF-IDF method
            return self._calculate_tfidf_similarity(user_ingredients, recipes)
        else:
            # Use simple similarity method
            return self._calculate_simple_similarity(user_ingredients, recipes)
    
    def _calculate_tfidf_similarity(self, user_ingredients, recipes):
        """Calculate TF-IDF cosine similarity scores"""
        # Clean user ingredients
        user_ingredients_clean = self.clean_ingredients_text(user_ingredients)
        
        # Prepare all ingredient texts (user + recipes)
        all_ingredients = [user_ingredients_clean]
        all_ingredients.extend([recipe['ingredients_text'] for recipe in recipes])
        
        try:
            # Fit TF-IDF vectorizer
            tfidf_matrix = self.vectorizer.fit_transform(all_ingredients)
            
            # Calculate cosine similarity between user ingredients and each recipe
            user_vector = tfidf_matrix[0:1]  # First row is user ingredients
            recipe_vectors = tfidf_matrix[1:]  # Rest are recipes
            
            similarities = cosine_similarity(user_vector, recipe_vectors)[0]
            
            # Add similarity scores to recipes
            for i, recipe in enumerate(recipes):
                recipe['similarity_score'] = float(similarities[i])
            
            # Sort by similarity score (descending)
            recipes.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            return recipes
            
        except Exception as e:
            print(f"Error calculating TF-IDF similarities: {e}")
            # Fallback to simple method
            return self._calculate_simple_similarity(user_ingredients, recipes)
    
    def _calculate_simple_similarity(self, user_ingredients, recipes):
        """Calculate simple similarity scores based on common words"""
        try:
            # Calculate simple similarity for each recipe
            for recipe in recipes:
                recipe['similarity_score'] = self.simple_similarity_score(
                    user_ingredients, 
                    recipe['ingredients_text']
                )
            
            # Sort by similarity score (descending)
            recipes.sort(key=lambda x: x['similarity_score'], reverse=True)
            
            return recipes
            
        except Exception as e:
            print(f"Error calculating simple similarities: {e}")
            # Return recipes without similarity scores
            for recipe in recipes:
                recipe['similarity_score'] = 0.0
            return recipes
    
    def get_recipe_recommendations(self, user_ingredients, max_results=8):
        """Get recipe recommendations based on user ingredients - includes Indian and international recipes"""
        all_recipes = []
        
        # 1. Get Indian recipes (local database)
        indian_recipes = search_indian_recipes_by_ingredients(user_ingredients)
        if indian_recipes:
            # Add source identifier for UI display
            for recipe in indian_recipes:
                recipe['source'] = '🇮🇳 Indian'
                recipe['region'] = recipe.get('region', 'India')
            all_recipes.extend(indian_recipes)
        
        # 2. Get international recipes from APIs
        if self.api_key:
            api_recipes = self.fetch_recipes_spoonacular(user_ingredients)
            for recipe in api_recipes:
                recipe['source'] = '🌍 International'
        else:
            api_recipes = self.fetch_recipes_themealdb(user_ingredients)
            for recipe in api_recipes:
                recipe['source'] = '🌍 International'
        
        all_recipes.extend(api_recipes)
        
        # 3. Calculate similarity scores for all recipes (Indian + International)
        scored_recipes = self.calculate_similarity_scores(user_ingredients, all_recipes)
        
        # 4. Return top results with natural mix of Indian and international
        return scored_recipes[:max_results]
    
    def cache_recipe_results(self, ingredients, recipes):
        """Cache recipe results to reduce API calls"""
        for recipe in recipes:
            cache_entry = RecipeCache(
                ingredients_text=ingredients,
                recipe_json=json.dumps(recipe),
                similarity_score=recipe.get('similarity_score', 0.0)
            )
            db.session.add(cache_entry)
        
        try:
            db.session.commit()
        except Exception as e:
            print(f"Error caching recipes: {e}")
            db.session.rollback()
    
    def get_cached_recipes(self, ingredients, similarity_threshold=0.7):
        """Get cached recipes for similar ingredient combinations"""
        # This is a simple implementation - in production you might want more sophisticated matching
        cached_recipes = RecipeCache.query.filter(
            RecipeCache.similarity_score >= similarity_threshold
        ).order_by(RecipeCache.similarity_score.desc()).limit(10).all()
        
        results = []
        for cached in cached_recipes:
            try:
                recipe_data = json.loads(cached.recipe_json)
                results.append(recipe_data)
            except json.JSONDecodeError:
                continue
        
        return results