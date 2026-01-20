#!/usr/bin/env python3
"""
Quick test to verify the analyzer works end-to-end.
"""

import requests
import json

# Test post
test_post = {
    "content": "Just launched a new AI tool that analyzes code quality! What do you think? 🚀",
    "media_type": "image"
}

print("🧪 Testing X Algo Analyst API...")
print(f"Post: {test_post['content']}\n")

try:
    response = requests.post(
        "http://localhost:8000/analyze",
        json=test_post,
        timeout=30
    )

    if response.status_code == 200:
        result = response.json()
        print("✅ Analysis successful!\n")
        print(f"📊 SCORE: {result['score']}/100 ({result['grade']})")
        print(f"\n✅ STRENGTHS:")
        for i, strength in enumerate(result['strengths'], 1):
            print(f"   {i}. {strength}")

        if result.get('weaknesses'):
            print(f"\n⚠️  WEAKNESSES:")
            for i, weakness in enumerate(result['weaknesses'], 1):
                print(f"   {i}. {weakness}")

        print(f"\n💡 TOP RECOMMENDATIONS:")
        for i, rec in enumerate(result['recommendations'][:3], 1):
            print(f"   {i}. [{rec['impact'].upper()}] {rec['title']}")
            print(f"      → {rec['description']}")

        print(f"\n📝 {result['explanation']}")
        print(f"\n🤖 Provider used: {result.get('provider_used', 'unknown')}")
    else:
        print(f"❌ Error {response.status_code}: {response.text}")

except requests.exceptions.ConnectionError:
    print("❌ Server not running!")
    print("\nStart the server with: python3 run.py")
except Exception as e:
    print(f"❌ Error: {e}")
