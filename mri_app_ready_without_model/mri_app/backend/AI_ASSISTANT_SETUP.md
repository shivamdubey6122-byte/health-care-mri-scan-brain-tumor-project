# AI Assistant Setup Guide

The AI Assistant now uses real-time AI APIs to provide dynamic, contextual answers to health questions.

## Quick Setup (Recommended - Free)

### Option 1: Groq API (Free, Fast, No Credit Card)

1. **Get a free API key:**
   - Go to: https://console.groq.com/
   - Sign up for a free account (no credit card required)
   - Navigate to "API Keys" section
   - Create a new API key
   - Copy the API key

2. **Set the API key as environment variable:**
   
   **Windows (PowerShell):**
   ```powershell
   $env:GROQ_API_KEY="your-api-key-here"
   ```
   
   **Windows (Command Prompt):**
   ```cmd
   set GROQ_API_KEY=your-api-key-here
   ```
   
   **Linux/Mac:**
   ```bash
   export GROQ_API_KEY="your-api-key-here"
   ```

3. **Or create a `.env` file in the backend directory:**
   ```
   GROQ_API_KEY=your-api-key-here
   ```
   
   Then install python-dotenv:
   ```bash
   pip install python-dotenv
   ```
   
   And add to app.py:
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

### Option 2: OpenAI API (Paid, but more accurate)

1. **Get an API key:**
   - Go to: https://platform.openai.com/api-keys
   - Sign up/login
   - Create a new API key
   - Copy the API key

2. **Set the API key:**
   ```powershell
   $env:OPENAI_API_KEY="your-api-key-here"
   ```

## How It Works

1. **With API Key:** The assistant uses real-time AI (Groq or OpenAI) to generate contextual, dynamic answers
   - "What is cancer?" → Definition and explanation
   - "How to cure cancer?" → Treatment-focused answer
   - Different questions get different, relevant answers

2. **Without API Key:** Falls back to improved template-based responses with better intent detection

## Testing

After setting up, restart your backend server and try:
- "What is cancer?"
- "How to cure cancer?"
- "What are the symptoms of cancer?"

You should get different, contextual answers for each question!

## Benefits

✅ **Real-time AI responses** - Dynamic answers, not templates
✅ **Context-aware** - Understands question intent
✅ **Free tier available** - Groq offers free API access
✅ **Fast responses** - Groq is optimized for speed
✅ **Fallback system** - Works even without API key

