# LLM-Powered Recipe Generation Setup Guide

Your Food Waste Management app now has **FREE AI-powered recipe generation** using Large Language Models (LLMs)!

## 🎉 What's New?

- **AI Recipe Generation**: Generate custom recipes based on your ingredients
- **Free APIs**: Uses Google Gemini (free tier) and Hugging Face (free)
- **Smart Preferences**: Specify dietary restrictions, cuisine styles, cooking time, etc.
- **Two Modes**:
  1. **Find Matching Recipes**: Original ML-based matching with existing recipe databases
  2. **Generate AI Recipe**: NEW! AI creates custom recipes just for you

## 🚀 Quick Start (Free Options)

### Option 1: Google Gemini (Recommended - Best Quality)

Google Gemini is **100% free** with generous limits (60 requests per minute).

#### Steps:
1. **Get Your Free API Key**
   - Visit: https://makersuite.google.com/app/apikey
   - Sign in with your Google account
   - Click "Create API Key"
   - Copy your API key

2. **Set Environment Variable**
   
   **Windows (PowerShell):**
   ```powershell
   $env:GEMINI_API_KEY="your_api_key_here"
   ```
   
   **Windows (CMD):**
   ```cmd
   set GEMINI_API_KEY=your_api_key_here
   ```
   
   **Linux/Mac:**
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```

3. **Make it Permanent (Optional)**
   
   **Windows:**
   - Search "Environment Variables" in Windows
   - Add new System/User variable:
     - Name: `GEMINI_API_KEY`
     - Value: your_api_key_here
   
   **Linux/Mac:**
   Add to `~/.bashrc` or `~/.zshrc`:
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```

4. **Restart Your App**
   ```bash
   py app.py
   ```

### Option 2: Hugging Face (Also Free!)

Hugging Face offers free API access to powerful LLMs.

#### Steps:
1. **Get Your Free Token**
   - Visit: https://huggingface.co/settings/tokens
   - Sign up for a free account
   - Click "New token"
   - Give it a name (e.g., "recipe-generator")
   - Copy your token

2. **Set Environment Variable**
   
   **Windows (PowerShell):**
   ```powershell
   $env:HUGGINGFACE_API_KEY="your_token_here"
   ```
   
   **Windows (CMD):**
   ```cmd
   set HUGGINGFACE_API_KEY=your_token_here
   ```
   
   **Linux/Mac:**
   ```bash
   export HUGGINGFACE_API_KEY="your_token_here"
   ```

3. **Restart Your App**

## 📖 How to Use

### In the Home User Dashboard:

1. **Enter Your Ingredients**
   - Type ingredients separated by commas
   - Example: "chicken, rice, tomatoes, onions, garlic"

2. **Choose Your Method**:
   
   **A. Find Matching Recipes (Original)**
   - Click "Find Matching Recipes"
   - Gets recipes from databases that match your ingredients
   - Shows Indian + International options
   
   **B. Generate AI Recipe (NEW!)**
   - Click "Generate AI Recipe"
   - AI creates a custom recipe just for you
   - Add preferences like:
     - "vegetarian"
     - "spicy, Indian style"
     - "quick meal under 30 minutes"
     - "healthy, low carb"

### Example Usage:

**Ingredients:** chicken, rice, curry powder, coconut milk, spinach

**Preferences:** Indian style, medium spicy, under 45 minutes

**Result:** AI generates a complete custom recipe with:
- Exact ingredient quantities
- Step-by-step instructions
- Cooking time
- Servings
- Difficulty level

## 🆓 Pricing (It's Free!)

### Google Gemini Free Tier:
- **Uses Gemini 2.5 Flash** (latest model)
- **15 requests per minute**
- **1,500 requests per day**
- **10 million tokens per day**
- More than enough for personal use!

### Hugging Face Free Tier:
- **Unlimited requests** (with rate limiting)
- Some models are completely free
- No credit card required

## 🔧 Troubleshooting

### "API Setup Required" Message

**Problem:** You see a message about setting up API keys

**Solution:** You need to set up at least one free API key (see above)

### App Works Without API Keys

**Yes!** The app still works without LLM API keys:
- Original recipe matching (ML-based) always works
- Uses TheMealDB (free, no key needed)
- Indian recipes database (built-in)
- LLM generation will show setup instructions

### Check LLM Status

The dashboard shows:
- 🤖 **ML Powered** badge: Always visible (original features)
- ⭐ **AI LLM Ready** badge: Shows when API key is configured

## 🎯 Best Practices

1. **Start with Gemini** - Best quality, easiest setup
2. **Be Specific** - More ingredient details = better recipes
3. **Use Preferences** - Dietary needs, cuisine style, cooking time
4. **Try Both Modes**:
   - Use "Find Matching" for proven recipes
   - Use "Generate AI" for creative, custom recipes

## 📚 API Documentation

- **Google Gemini**: https://ai.google.dev/docs
- **Hugging Face**: https://huggingface.co/docs/api-inference

## 🔐 Security Notes

- API keys are stored as environment variables
- Never commit API keys to version control
- Keys are only used server-side
- Both services are reputable and secure

## 🎨 Features

### AI Recipe Generation Includes:
- ✅ Custom recipe name
- ✅ Complete ingredient list with quantities
- ✅ Detailed step-by-step instructions
- ✅ Cooking time estimation
- ✅ Number of servings
- ✅ Difficulty level
- ✅ Respects dietary preferences
- ✅ Adapts to cuisine styles

## 💡 Examples of What You Can Generate

**Example 1:**
- Ingredients: "eggs, spinach, cheese, bread"
- Preferences: "quick breakfast, under 15 minutes"
- Result: Spinach & Cheese Omelet with Toast

**Example 2:**
- Ingredients: "chickpeas, tomatoes, curry powder, rice"
- Preferences: "vegan, Indian style, spicy"
- Result: Chana Masala with Jeera Rice

**Example 3:**
- Ingredients: "pasta, garlic, olive oil, cherry tomatoes"
- Preferences: "Italian, simple, under 20 minutes"
- Result: Aglio e Olio with Cherry Tomatoes

## 🆘 Support

If you encounter issues:
1. Check environment variables are set correctly
2. Restart your terminal/app after setting variables
3. Verify API key is valid (visit provider website)
4. Check internet connection

---

**Enjoy your FREE AI-powered recipe generation! 🎉👨‍🍳**
