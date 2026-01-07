import httpx
import os

EXTERNAL_API_URL = os.getenv("EXTERNAL_API_URL")

async def generate_ai_summary(content: str) -> str:
    """
    Simulates sending data to an LLM provider.
    We use httpbin to echo data back, mimicking a processing step.
    """
    async with httpx.AsyncClient(timeout=5.0) as client: # Timeout handling 
        try:
            payload = {"content": content, "instruction": "summarize"}
            response = await client.post(EXTERNAL_API_URL, json=payload)
            response.raise_for_status()
            
            data = response.json()
            return f"Auto-Generated Summary for: {content[:20]}..."
        except httpx.HTTPError as e:
            return "Summary unavailable (External Service Down)"