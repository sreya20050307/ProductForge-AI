import os
import asyncio
from dotenv import load_dotenv
from openai import AsyncOpenAI
import google.generativeai as genai

load_dotenv()

async def test_openai():
    key = os.getenv("OPENAI_API_KEY")
    print(f"Testing OpenAI with key: {key[:10]}...")
    client = AsyncOpenAI(api_key=key)
    try:
        res = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "say hello"}],
            max_tokens=5
        )
        print(f"OpenAI Success: {res.choices[0].message.content}")
    except Exception as e:
        print(f"OpenAI Failed: {e}")

async def test_gemini():
    key = os.getenv("GEMINI_API_KEY")
    print(f"Testing Gemini with key: {key[:10]}...")
    genai.configure(api_key=key)
    try:
        model = genai.GenerativeModel('gemini-pro')
        res = model.generate_content("say hello")
        print(f"Gemini Success: {res.text}")
    except Exception as e:
        print(f"Gemini Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_openai())
    asyncio.run(test_gemini())
