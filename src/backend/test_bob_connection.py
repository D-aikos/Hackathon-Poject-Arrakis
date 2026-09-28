import asyncio
import httpx
from src.backend.app.core.config import settings

async def test_bob():
    print(f"URL: {settings.BOB_API_URL}")
    print(f"KEY: {settings.BOB_API_KEY[:5]}...")
    if not settings.BOB_API_URL:
        print("ERROR: URL is missing.")
        return
        
    async with httpx.AsyncClient() as client:
        header_variants = [
            {"Authorization": f"Bearer {settings.BOB_API_KEY}", "Content-Type": "application/json"},
            {"x-api-key": settings.BOB_API_KEY, "Content-Type": "application/json"},
            {"api-key": settings.BOB_API_KEY, "Content-Type": "application/json"},
            {"Authorization": f"ApiKey {settings.BOB_API_KEY}", "Content-Type": "application/json"},
        ]
        
        payload = {
            "model": settings.BOB_MODEL or "ibm/granite-13b-chat-v2",
            "messages": [{"role": "user", "content": "Hello Bob!"}]
        }
        
        for headers in header_variants:
            print(f"\n--- Testing headers: {list(headers.keys())} ---")
            try:
                response = await client.post(settings.BOB_API_URL, json=payload, headers=headers)
                print(f"Status: {response.status_code}")
                print(response.text)
            except Exception as e:
                print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_bob())
