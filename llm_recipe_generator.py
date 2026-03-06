"""
LLM-Powered Recipe Generator
Uses free AI models (Google Gemini & Hugging Face) to generate personalized recipes
"""

import os
import json
import re
import time
import random
from typing import List, Dict, Optional

class LLMRecipeGenerator:
    """Generate recipes using free LLM APIs"""
    
    def __init__(self):
        """Initialize LLM recipe generator with multiple free providers"""
        self.gemini_api_key = os.environ.get('GEMINI_API_KEY')
        self.hf_api_key = os.environ.get('HUGGINGFACE_API_KEY')
        self.genai = None
        self.gemini_model = None
        
        # Try to initialize Gemini if API key is available
        if self.gemini_api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.gemini_api_key)
                self.genai = genai
                
                # Use Gemini 2.5 Flash (fast and reliable)
                self.gemini_model = genai.GenerativeModel('gemini-2.5-flash')
                print(f"✓ Google Gemini initialized (gemini-2.5-flash)")
                    
            except ImportError as ie:
                print(f"Gemini import failed: {ie}")
                print("  Tip: Run 'py -m pip install --upgrade google-generativeai'")
            except Exception as e:
                print(f"Gemini initialization failed: {e}")
        
        
        # Hugging Face as fallback
        self.hf_available = False
        if self.hf_api_key:
            try:
                from huggingface_hub import InferenceClient
                self.hf_client = InferenceClient(token=self.hf_api_key)
                self.hf_available = True
                print("✓ Hugging Face initialized")
            except Exception as e:
                print(f"Hugging Face initialization failed: {e}")
    
    def generate_recipe(self, ingredients: str, preferences: str = "") -> Dict:
        """
        Generate a recipe using LLM based on available ingredients
        
        Args:
            ingredients: Comma-separated list of ingredients
            preferences: Optional dietary preferences or cuisine type
            
        Returns:
            Dictionary containing generated recipe with title, ingredients, and instructions
        """
        # Try Gemini first (best quality)
        if self.gemini_model:
            try:
                return self._generate_with_gemini(ingredients, preferences)
            except Exception as e:
                print(f"Gemini generation failed: {e}")
        
        # Try Hugging Face as fallback
        if self.hf_available:
            try:
                return self._generate_with_huggingface(ingredients, preferences)
            except Exception as e:
                print(f"Hugging Face generation failed: {e}")
        
        # If both fail, provide a quick template-based recipe
        return self._generate_template_recipe(ingredients, preferences)
    
    def _generate_with_gemini(self, ingredients: str, preferences: str) -> Dict:
        """Generate recipe using Google Gemini with timeout and retry"""
        prompt = self._create_prompt(ingredients, preferences)
        
        max_retries = 3
        timeout_seconds = 15  # 15 second timeout
        
        for attempt in range(max_retries):
            try:
                print(f"Generating recipe (attempt {attempt + 1}/{max_retries})...")
                
                # Generate content with timeout and safety settings
                response = self.gemini_model.generate_content(
                    prompt,
                    generation_config=self.genai.types.GenerationConfig(
                        temperature=0.7,
                        max_output_tokens=1024,  # Reduced for faster response
                    ),
                    request_options={'timeout': timeout_seconds}
                )
                
                if response.text:
                    recipe_text = response.text
                    # Parse the response into structured format
                    return self._parse_recipe_response(recipe_text, "Google Gemini AI")
                else:
                    raise Exception("Empty response from Gemini")
                    
            except Exception as e:
                error_msg = str(e).lower()
                print(f"Attempt {attempt + 1} failed: {e}")
                
                # If it's a quota/rate limit error, wait and retry
                if "quota" in error_msg or "rate" in error_msg or "timeout" in error_msg:
                    if attempt < max_retries - 1:
                        wait_time = random.uniform(2, 5)
                        print(f"Rate limited/timeout, waiting {wait_time:.1f}s before retry...")
                        time.sleep(wait_time)
                        continue
                
                # If final attempt or non-retryable error, raise
                if attempt == max_retries - 1:
                    print(f"All {max_retries} attempts failed. Final error: {e}")
                    raise Exception(f"Gemini generation failed after {max_retries} attempts: {e}")
    
    def _generate_with_huggingface(self, ingredients: str, preferences: str) -> Dict:
        """Generate recipe using Hugging Face models"""
        prompt = self._create_prompt(ingredients, preferences)
        
        # Use a free text generation model
        response = self.hf_client.text_generation(
            prompt,
            model="mistralai/Mistral-7B-Instruct-v0.2",
            max_new_tokens=1000,
            temperature=0.7
        )
        
        return self._parse_recipe_response(response, "Hugging Face AI")
    
    def _create_prompt(self, ingredients: str, preferences: str) -> str:
        """Create a concise prompt for faster recipe generation"""
        base_prompt = f"""Create a quick recipe using: {ingredients}
{f'Style: {preferences}' if preferences else ''}

Format:
TITLE: [name]
INGREDIENTS:
- [item 1]
- [item 2]
INSTRUCTIONS:
1. [step 1]
2. [step 2]
TIME: [minutes]
SERVINGS: [number]
DIFFICULTY: [Easy/Medium/Hard]

Keep it practical and concise."""
        
        return base_prompt
    
    def _parse_recipe_response(self, response_text: str, source: str) -> Dict:
        """Parse LLM response into structured recipe format"""
        try:
            # Extract recipe title (handle both TITLE: and RECIPE TITLE: formats)
            title_match = re.search(r'(?:RECIPE )?TITLE:?\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
            title = title_match.group(1).strip() if title_match else "AI Generated Recipe"
            
            # Extract ingredients section
            ingredients = []
            ingredients_match = re.search(r'INGREDIENTS:?\s*\n((?:[-•*]\s*.+?\n)+)', response_text, re.IGNORECASE | re.DOTALL)
            if ingredients_match:
                ingredients_text = ingredients_match.group(1)
                ingredients = [line.strip('- •*').strip() for line in ingredients_text.split('\n') if line.strip()]
            
            # Extract instructions
            instructions = []
            instructions_match = re.search(r'INSTRUCTIONS:?\s*\n((?:\d+\.?\s*.+?\n)+)', response_text, re.IGNORECASE | re.DOTALL)
            if instructions_match:
                instructions_text = instructions_match.group(1)
                instructions = [re.sub(r'^\d+\.?\s*', '', line).strip() for line in instructions_text.split('\n') if line.strip()]
            
            # Extract metadata (handle both TIME: and COOKING TIME: formats)
            cooking_time_match = re.search(r'(?:COOKING )?TIME:?\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
            cooking_time = cooking_time_match.group(1).strip() if cooking_time_match else "30-45 minutes"
            
            servings_match = re.search(r'SERVINGS:?\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
            servings = servings_match.group(1).strip() if servings_match else "4"
            
            difficulty_match = re.search(r'DIFFICULTY:?\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
            difficulty = difficulty_match.group(1).strip() if difficulty_match else "Medium"
            
            # If parsing failed, try to extract any useful content
            if not ingredients and not instructions:
                # Fallback: split response into lines and try to make sense of it
                lines = [line.strip() for line in response_text.split('\n') if line.strip()]
                if len(lines) > 5:
                    ingredients = lines[1:min(10, len(lines)//2)]
                    instructions = lines[len(lines)//2:]
            
            return {
                "title": title,
                "ingredients": ingredients if ingredients else ["Check the full recipe below"],
                "instructions": instructions if instructions else [response_text],
                "cooking_time": cooking_time,
                "servings": servings,
                "difficulty": difficulty,
                "source": source,
                "image": "https://via.placeholder.com/300x200?text=AI+Generated+Recipe"
            }
            
        except Exception as e:
            print(f"Error parsing recipe: {e}")
            # Return raw response as fallback
            return {
                "title": "AI Generated Recipe",
                "ingredients": ["See instructions below for details"],
                "instructions": [response_text],
                "cooking_time": "Varies",
                "servings": "Varies",
                "difficulty": "Medium",
                "source": source,
                "image": "https://via.placeholder.com/300x200?text=AI+Generated+Recipe"
            }
    
    def generate_multiple_recipes(self, ingredients: str, preferences: str = "", count: int = 3) -> List[Dict]:
        """Generate multiple recipe variations"""
        recipes = []
        
        cuisines = ["Italian", "Asian", "Mexican", "Mediterranean", "Indian"]
        
        for i in range(min(count, len(cuisines))):
            cuisine_pref = f"{preferences}, {cuisines[i]} style" if preferences else f"{cuisines[i]} style"
            try:
                recipe = self.generate_recipe(ingredients, cuisine_pref)
                recipes.append(recipe)
            except Exception as e:
                print(f"Error generating recipe {i+1}: {e}")
        
        return recipes if recipes else [self.generate_recipe(ingredients, preferences)]
    
    def _generate_template_recipe(self, ingredients: str, preferences: str) -> Dict:
        """Generate a simple template-based recipe when AI services fail"""
        ingredient_list = [ing.strip() for ing in ingredients.split(',')]
        main_ingredient = ingredient_list[0] if ingredient_list else "mixed ingredients"
        
        # Simple template-based recipe
        return {
            "title": f"Quick {main_ingredient.title()} Recipe",
            "ingredients": [
                f"{main_ingredient} - as needed",
                *[f"{ing.strip()} - to taste" for ing in ingredient_list[1:5]],
                "Salt and pepper - to taste",
                "Oil for cooking - 2 tbsp"
            ],
            "instructions": [
                f"Prepare and clean the {main_ingredient}.",
                "Heat oil in a pan over medium heat.",
                f"Cook the {main_ingredient} until tender.",
                "Add other ingredients and season to taste.",
                "Cook for 10-15 minutes until flavors blend.",
                "Serve hot and enjoy!"
            ],
            "cooking_time": "20-30 minutes",
            "servings": "2-4",
            "difficulty": "Easy",
            "source": "Template Recipe (AI Unavailable)",
            "image": "https://via.placeholder.com/300x200?text=Quick+Recipe"
        }
    
    def is_available(self) -> bool:
        """Check if any LLM service is available"""
        return self.gemini_model is not None or self.hf_available


# Test function
if __name__ == "__main__":
    generator = LLMRecipeGenerator()
    
    if generator.is_available():
        print("Testing LLM Recipe Generator...")
        recipe = generator.generate_recipe("chicken, rice, tomatoes, onions", "healthy, quick")
        print(f"\nGenerated Recipe: {recipe['title']}")
        print(f"Source: {recipe['source']}")
        print(f"\nIngredients: {len(recipe['ingredients'])} items")
        print(f"Instructions: {len(recipe['instructions'])} steps")
    else:
        print("No LLM service available. Please set up API keys.")
        print(generator.generate_recipe("test", ""))
