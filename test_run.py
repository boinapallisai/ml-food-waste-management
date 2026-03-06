import sys
import traceback

try:
    print("Importing app...")
    from app import app
    print("✓ App imported")
    
    print("\nStarting Flask server...")
    app.run(debug=False, port=5000)
except Exception as e:
    print(f"\n❌ Error: {e}")
    traceback.print_exc()
    sys.exit(1)
