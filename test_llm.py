#!/usr/bin/env python
"""Test LLM recipe generation"""

from llm_recipe_generator import LLMRecipeGenerator

print("=" * 60)
print("Testing LLM Recipe Generator")
print("=" * 60)

# Initialize generator
gen = LLMRecipeGenerator()

print(f"\n✓ LLM Available: {gen.is_available()}")
print(f"✓ Has Gemini: {gen.gemini_model is not None}")
print(f"✓ API Key Set: {gen.gemini_api_key is not None}")

if gen.is_available():
    print("\n" + "=" * 60)
    print("Generating test recipe...")
    print("=" * 60)
    
    try:
        recipe = gen.generate_recipe(
            ingredients="chicken, rice, tomatoes",
            preferences="Indian style, quick"
        )
        
        print(f"\n✅ SUCCESS!")
        print(f"Title: {recipe['title']}")
        print(f"Source: {recipe['source']}")
        print(f"Cooking Time: {recipe['cooking_time']}")
        print(f"Servings: {recipe['servings']}")
        print(f"Difficulty: {recipe['difficulty']}")
        print(f"\nIngredients ({len(recipe['ingredients'])} items):")
        for ing in recipe['ingredients'][:3]:
            print(f"  - {ing}")
        if len(recipe['ingredients']) > 3:
            print(f"  ... and {len(recipe['ingredients']) - 3} more")
        
        print(f"\nInstructions ({len(recipe['instructions'])} steps):")
        for i, step in enumerate(recipe['instructions'][:3], 1):
            print(f"  {i}. {step[:60]}...")
        if len(recipe['instructions']) > 3:
            print(f"  ... and {len(recipe['instructions']) - 3} more steps")
        
        print("\n" + "=" * 60)
        print("✅ LLM Recipe Generation is WORKING!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
else:
    print("\n❌ LLM not available - check API key setup")
