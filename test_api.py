import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

print(f"API Key loaded: {api_key[:8]}... (Total length: {len(api_key) if api_key else 0})")

if not api_key:
    print("❌ ERROR: .env not found or GEMINI_API_KEY is empty!")
    exit()

client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Say hello in one word",
    )
    print("✅ SUCCESS! Gemini response:", response.text)
except Exception as e:
    print("❌ API CALL FAILED:", e)