import asyncio
import sys
from pathlib import Path

# Add project root to sys.path so the script can be executed standalone
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.backend.app.core.config import settings

try:
    from google import genai
except ImportError:
    genai = None

async def test_gemini():
    print(f"KEY: {settings.GEMINI_API_KEY[:5]}..." if settings.GEMINI_API_KEY else "KEY: missing")
    if not settings.GEMINI_API_KEY:
        print("ERROR: GEMINI_API_KEY is missing.")
        return
        
    if genai is None:
        print("ERROR: google-genai is not installed.")
        return
        
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    
    model_name = settings.GEMINI_MODEL or "gemini-3.8-flash"
    print(f"\n--- Testing Gemini connection with model {model_name} ---")
    
    try:
        response = client.models.generate_content(
            model=model_name,
            contents="Hello Gemini!",
        )
        print(f"Status: Success")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_gemini())
