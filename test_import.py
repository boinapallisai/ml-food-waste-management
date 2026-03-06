try:
    import google
    print("✓ google module found at:", google.__path__)
except ImportError as e:
    print("❌ Cannot import google:", e)

try:
    import google.generativeai as genai
    print("✓ google.generativeai imported successfully")
    print("  Version:", genai.__version__ if hasattr(genai, '__version__') else 'unknown')
except ImportError as e:
    print("❌ Cannot import google.generativeai:", e)
