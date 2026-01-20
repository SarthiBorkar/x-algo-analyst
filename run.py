#!/usr/bin/env python3
"""
Quick start script for X Algo Analyst API.
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def check_environment():
    """Check if environment is properly configured."""
    print("🔍 Checking environment configuration...")

    env_file = project_root / ".env"
    if not env_file.exists():
        print("❌ .env file not found!")
        print("📝 Creating .env from .env.example...")
        example_file = project_root / ".env.example"
        if example_file.exists():
            with open(example_file) as f:
                content = f.read()
            with open(env_file, "w") as f:
                f.write(content)
            print("✅ .env file created. Please add your API keys before running.")
            return False
        else:
            print("❌ .env.example not found!")
            return False

    # Load environment
    from dotenv import load_dotenv
    load_dotenv()

    # Check for at least one API key
    api_keys = {
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "GROQ_API_KEY": os.getenv("GROQ_API_KEY"),
        "PERPLEXITY_API_KEY": os.getenv("PERPLEXITY_API_KEY"),
    }

    configured_keys = [k for k, v in api_keys.items() if v and v != "your_key_here" and v != "your_api_key_here"]

    if not configured_keys:
        print("❌ No LLM API keys configured!")
        print("📝 Please add at least one API key to .env:")
        for key in api_keys.keys():
            print(f"   - {key}")
        return False

    print(f"✅ Configured providers: {', '.join([k.replace('_API_KEY', '') for k in configured_keys])}")
    return True


def main():
    """Main entry point."""
    print("🚀 X Algo Analyst - Starting...")
    print()

    # Check environment
    if not check_environment():
        print()
        print("⚠️  Please configure your .env file and try again.")
        sys.exit(1)

    print()
    print("🌐 Starting FastAPI server...")
    print()

    # Import and run uvicorn
    import uvicorn

    port = int(os.getenv("API_PORT", 8000))
    host = os.getenv("API_HOST", "0.0.0.0")

    print(f"📡 API will be available at:")
    print(f"   - http://localhost:{port}")
    print(f"   - http://localhost:{port}/docs (Swagger UI)")
    print(f"   - http://localhost:{port}/redoc (ReDoc)")
    print()
    print("Press CTRL+C to stop the server")
    print()

    try:
        uvicorn.run(
            "src.api.main:app",
            host=host,
            port=port,
            reload=True,
            log_level=os.getenv("LOG_LEVEL", "info").lower(),
        )
    except KeyboardInterrupt:
        print()
        print("👋 Server stopped")
        sys.exit(0)


if __name__ == "__main__":
    main()
