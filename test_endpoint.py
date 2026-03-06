"""Test LLM endpoint directly"""
import requests

# Test the endpoint
url = "http://127.0.0.1:5000/generate_llm_recipe"
data = {
    'ingredients': 'chicken, rice, tomatoes',
    'preferences': 'Indian style'
}

print("Testing LLM endpoint...")
print(f"URL: {url}")
print(f"Data: {data}")
print("\nMake sure Flask is running, then press Enter to test...")
input()

try:
    response = requests.post(url, data=data)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"\nError: {e}")
