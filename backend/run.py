#!/usr/bin/env python3
"""
Meme Generator API - Run script
"""

import os
import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app import create_app

# Create application
app = create_app(os.getenv("FLASK_ENV", "development"))


if __name__ == "__main__":
    # Configuration
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "true").lower() == "true"

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                   🎭 MEME GENERATOR API 🎭                    ║
╠══════════════════════════════════════════════════════════════╣
║  Server: http://{host}:{port}
║  API Docs: http://{host}:{port}/api/v1/health
║  Debug Mode: {debug}
╠══════════════════════════════════════════════════════════════╣
║  Endpoints:                                                   ║
║  • GET  /api/v1/health          - Health check               ║
║  • GET  /api/v1/providers       - List AI providers          ║
║  • GET  /api/v1/templates       - List meme templates        ║
║  • POST /api/v1/generate        - Generate meme              ║
║  • POST /api/v1/generate/quick  - Quick generate             ║
║  • POST /api/v1/suggestions     - Get meme suggestions       ║
║  • POST /api/v1/generate/batch  - Batch generate memes       ║
╚══════════════════════════════════════════════════════════════╝
    """)

    # Check API keys
    providers_status = {
        "OpenAI": "✓" if os.getenv("OPENAI_API_KEY") else "✗",
        "Anthropic": "✓" if os.getenv("ANTHROPIC_API_KEY") else "✗",
        "Google": "✓" if os.getenv("GOOGLE_API_KEY") else "✗"
    }

    print("Provider API Keys Status:")
    for provider, status in providers_status.items():
        print(f"  {status} {provider}")
    print()

    # Run server
    app.run(host=host, port=port, debug=debug)
