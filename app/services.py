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
            # In a real scenario, this would be an OpenAI/Anthropic call
            payload = {"content": content, "instruction": "summarize"}
            response = await client.post(EXTERNAL_API_URL, json=payload)
            response.raise_for_status()
            
            # Simulate extracting a summary from the response
            data = response.json()
            # We just return a mock string to prove integration worked
            return f"Auto-Generated Summary for: {content[:20]}..."
        except httpx.HTTPError as e:
            # Fallback logic if external API fails 
            return "Summary unavailable (External Service Down)"