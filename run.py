#!/usr/bin/env python3
"""
Start script for X Algo Analyst API.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def check_environment():
    """Check if environment is properly configured."""
    env_file = project_root / ".env"
    if not env_file.exists():
        print("Error: .env file not found!")
        print("Please copy .env.example to .env and add your API keys.")
        return False

    # Load environment
    load_dotenv()

    # Check for at least one API key
    api_keys = {
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "GROQ_API_KEY": os.getenv("GROQ_API_KEY"),
        "PERPLEXITY_API_KEY": os.getenv("PERPLEXITY_API_KEY"),
    }

    configured = [k for k, v in api_keys.items()
                  if v and v not in ["your_key_here", "your_api_key_here", "your_anthropic_key_here", "your_openai_key_here", "your_groq_key_here", "your_perplexity_key_here"]]

    if not configured:
        print("Error: No LLM API keys configured!")
        print("Please add at least one API key to .env")
        return False

    print(f"Configured providers: {', '.join([k.replace('_API_KEY', '').lower() for k in configured])}")
    return True


def main():
    """Main entry point."""
    print("X Algo Analyst - Starting API server...")

    if not check_environment():
        print("\nConfiguration required. Please update .env and try again.")
        sys.exit(1)

    import uvicorn

    port = int(os.getenv("API_PORT", 8000))
    host = os.getenv("API_HOST", "0.0.0.0")

    print(f"\nAPI available at: http://localhost:{port}")
    print(f"API docs: http://localhost:{port}/docs")
    print("\nPress CTRL+C to stop\n")

    try:
        uvicorn.run(
            "src.api.main:app",
            host=host,
            port=port,
            reload=True,
            log_level=os.getenv("LOG_LEVEL", "info").lower(),
        )
    except KeyboardInterrupt:
        print("\nServer stopped")
        sys.exit(0)


if __name__ == "__main__":
    main()
