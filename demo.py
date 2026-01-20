#!/usr/bin/env python3
"""
Demo script showing different post quality levels.
"""

import requests
import json

def analyze(content, media_type="none", label=""):
    """Analyze a post and print results."""
    print(f"\n{'='*80}")
    print(f"  {label}")
    print(f"{'='*80}")
    print(f"POST: {content}")
    print(f"MEDIA: {media_type}")
    print(f"{'-'*80}")

    try:
        response = requests.post(
            "http://localhost:8000/analyze",
            json={"content": content, "media_type": media_type},
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            print(f"\n🏆 SCORE: {result['score']}/100 ({result['grade']})")

            print(f"\n📊 KEY SIGNALS:")
            p = result['predictions']
            print(f"   • P(favorite): {p['p_favorite']:.2f}")
            print(f"   • P(reply): {p['p_reply']:.2f}")
            print(f"   • P(repost): {p['p_repost']:.2f}")
            print(f"   • P(dwell): {p['p_dwell']:.2f}")
            print(f"   • Negative risk: {p['p_not_interested']:.2f}")

            print(f"\n💡 TOP 2 RECOMMENDATIONS:")
            for i, rec in enumerate(result['recommendations'][:2], 1):
                print(f"   {i}. [{rec['impact'].upper()}] {rec['title']}")

        else:
            print(f"❌ Error: {response.status_code}")

    except Exception as e:
        print(f"❌ Error: {e}")

print("🚀 X Algo Analyst - Demo")
print("Analyzing different post types to show how scoring works...\n")

# Test 1: Spam-like post (should score low)
analyze(
    "#follow #like #RT #share #viral Check this out!!!",
    "none",
    "TEST 1: SPAM POST (Expected: Low Score)"
)

# Test 2: Simple, weak post (should score medium-low)
analyze(
    "New blog post is up.",
    "none",
    "TEST 2: WEAK POST (Expected: Medium-Low Score)"
)

# Test 3: Good post with engagement hooks
analyze(
    "Just shipped our AI code analyzer that finds bugs 10x faster than manual review. What's your biggest code review pain point? Share below! 👇",
    "image",
    "TEST 3: STRONG POST (Expected: High Score)"
)

# Test 4: Excellent post with all best practices
analyze(
    "🚨 BREAKING: Our AI just caught a critical security bug that 5 senior devs missed in code review.\n\nThis is exactly why we built our new analyzer.\n\nWhat's the worst bug you've seen slip through? Reply with your horror stories 👇",
    "video",
    "TEST 4: VIRAL-WORTHY POST (Expected: Very High Score)"
)

print(f"\n{'='*80}")
print("✅ Demo complete! Notice how scores increase with:")
print("   • Clear value proposition")
print("   • Engaging questions")
print("   • Media attachments")
print("   • Emotional hooks")
print("   • Specific CTAs")
print(f"{'='*80}\n")
