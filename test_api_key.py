#!/usr/bin/env python3
"""
Quick test script to verify your API key works.
"""

import os
from dotenv import load_dotenv

load_dotenv()

def test_groq():
    """Test Groq API key."""
    key = os.getenv("GROQ_API_KEY")
    if not key or key == "your_groq_key_here":
        print("❌ Groq API key not configured")
        return False

    try:
        from groq import Groq
        client = Groq(api_key=key)
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": "Say 'hello' in one word"}],
            max_tokens=10,
        )
        print(f"✅ Groq API key works! Response: {response.choices[0].message.content}")
        return True
    except Exception as e:
        print(f"❌ Groq API key failed: {e}")
        return False

def test_openai():
    """Test OpenAI API key."""
    key = os.getenv("OPENAI_API_KEY")
    if not key or key == "your_openai_key_here":
        print("❌ OpenAI API key not configured")
        return False

    try:
        from openai import OpenAI
        client = OpenAI(api_key=key)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say 'hello' in one word"}],
            max_tokens=10,
        )
        print(f"✅ OpenAI API key works! Response: {response.choices[0].message.content}")
        return True
    except Exception as e:
        print(f"❌ OpenAI API key failed: {e}")
        return False

def test_anthropic():
    """Test Anthropic API key."""
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key or key == "your_anthropic_key_here":
        print("❌ Anthropic API key not configured")
        return False

    try:
        from anthropic import Anthropic
        client = Anthropic(api_key=key)
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "Say 'hello' in one word"}],
        )
        print(f"✅ Anthropic API key works! Response: {response.content[0].text}")
        return True
    except Exception as e:
        print(f"❌ Anthropic API key failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Testing API keys...\n")

    results = []
    results.append(("Groq", test_groq()))
    results.append(("OpenAI", test_openai()))
    results.append(("Anthropic", test_anthropic()))

    print("\n" + "="*50)
    working = [name for name, result in results if result]

    if working:
        print(f"✅ Working providers: {', '.join(working)}")
        print("\n🚀 You're ready to use X Algo Analyst!")
    else:
        print("❌ No working API keys found")
        print("\n📝 Please add at least one valid API key to .env")
        print("\nRecommended: Get Groq API key from https://console.groq.com")
