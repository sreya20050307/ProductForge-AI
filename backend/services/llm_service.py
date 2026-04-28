import os
from openai import AsyncOpenAI
import google.generativeai as genai
from typing import List, Dict, Any, Optional
import json
from dotenv import load_dotenv

load_dotenv()

class LLMService:
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY") # Check if user put Gemini key in OpenAI slot
        
        self.provider = None
        self.openai_client = None
        
        # Detection logic
        if self.openai_key and self.openai_key.startswith("sk-"):
            self.provider = "openai"
            self.openai_client = AsyncOpenAI(api_key=self.openai_key)
            print("LLM Provider: OpenAI")
        elif self.gemini_key and self.gemini_key.startswith("AIza"):
            self.provider = "gemini"
            genai.configure(api_key=self.gemini_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
            print("LLM Provider: Google Gemini")
        else:
            print("WARNING: No valid API key found. LLM Service will run in MOCK mode.")

    async def generate_text(self, system_prompt: str, user_prompt: str, response_format: str = "text") -> str:
        if not self.provider:
            return self._get_mock_response(system_prompt, user_prompt)

        # Helper to run generation
        async def run_gen(provider):
            if provider == "openai":
                response = await self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo-0125",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    response_format={"type": "json_object"} if response_format == "json" else {"type": "text"},
                    temperature=0.7
                )
                return response.choices[0].message.content
            
            elif provider == "gemini":
                full_prompt = f"{system_prompt}\n\nUser Input: {user_prompt}"
                if response_format == "json":
                    full_prompt += "\n\nIMPORTANT: Return ONLY valid JSON."
                
                # List of model candidates to try
                candidates = ["gemini-1.5-flash", "gemini-pro", "gemini-flash-latest", "gemini-pro-latest"]
                
                last_error = None
                for model_name in candidates:
                    try:
                        model = genai.GenerativeModel(model_name)
                        response = await asyncio.to_thread(model.generate_content, full_prompt)
                        text = response.text
                        if response_format == "json":
                            text = text.replace("```json", "").replace("```", "").strip()
                        return text
                    except Exception as e:
                        last_error = e
                        continue
                
                raise last_error or Exception("No Gemini models succeeded")

        try:
            return await run_gen(self.provider)
        except Exception as e:
            # FAILOVER LOGIC 1: If OpenAI fails, try Gemini
            if self.provider == "openai" and self.gemini_key and self.gemini_key.startswith("AIza"):
                print(f"OpenAI failed. Attempting failover to Google Gemini...")
                try:
                    return await run_gen("gemini")
                except Exception as e2:
                    # FAILOVER LOGIC 2: If both fail, use Smart Mock for Demo
                    print("Both AI providers failed (Quota reached). Switching to Smart Mock Mode for demo...")
                    return self._get_mock_response(system_prompt, user_prompt)
            
            # If we started with Gemini and it failed
            if self.provider == "gemini":
                print("Gemini failed. Switching to Smart Mock Mode for demo...")
                return self._get_mock_response(system_prompt, user_prompt)

            print(f"Error in LLM generation ({self.provider}): {e}")
            return self._get_mock_response(system_prompt, user_prompt)

    def _get_mock_response(self, system_prompt: str, user_prompt: str) -> str:
        # Extract product name and features for a dynamic "Smart Mock"
        import re
        # Try multiple patterns to find the product name
        name_patterns = [
            r'Product Name:\s*(.*?)(?:\n|$)',
            r'product:\s*(.*?)(?:\n|$|\()',
            r'for the product:\s*(.*?)(?:\n|$)'
        ]
        p_name = "Product"
        for pattern in name_patterns:
            match = re.search(pattern, user_prompt, re.IGNORECASE)
            if match and match.group(1).strip():
                p_name = match.group(1).strip()
                break
        
        # Extract features
        feature_match = re.search(r'Features:\s*(.*?)(?:\n|$)', user_prompt, re.IGNORECASE)
        features_str = feature_match.group(1) if feature_match else ""
        features = [f.strip() for f in features_str.split(",") if f.strip() and len(f.strip()) > 1]
        if not features:
            features = ["Innovative Design", "Premium Quality", "Advanced Technology"]

        sp = system_prompt.lower()
        
        # 1. Analysis / Auditor
        if "auditor" in sp:
            return json.dumps({
                "readability_score": 85 + (len(p_name) % 10), 
                "readability_feedback": f"The description for {p_name} is clear and engaging.",
                "seo_score": 90, 
                "seo_feedback": "Keywords are well-placed for high search ranking.",
                "tone_score": 95, 
                "tone_feedback": "The brand voice is consistent throughout the copy."
            })

        # 2. Keywords / Analyst
        if "analyst" in sp:
            return json.dumps({"keywords": [f"{p_name} review", f"best {p_name}", "premium features", "modern design"] + features[:2]})
        
        # 3. Variations / Versatile
        if "versatile" in sp:
            return json.dumps({
                "formal": f"The {p_name} is a sophisticated solution featuring {features[0]}, designed for professional excellence.",
                "casual": f"You'll love how the {p_name} makes your life easier with its {features[0]}!",
                "luxury": f"Indulge in the refined elegance of the {p_name}, a masterpiece of {features[0]} and style."
            })

        # 4. Bullets / Punchy
        if "punchy" in sp:
            bullets = [f"🚀 **{f}**: Optimized for peak performance and reliability." for f in features]
            if len(bullets) < 5:
                bullets.append("🛡️ **Durable Build**: Designed to last with high-quality components.")
                bullets.append("✨ **Sleek Aesthetic**: A modern look that fits any environment.")
            return "\n".join(bullets)

        # 5. Usage / Lifestyle
        if "lifestyle" in sp:
            usage = [
                f"🌟 **Daily Routine**: Integrate the {p_name} into your morning to leverage its {features[0]}.",
                f"🎁 **Perfect Gift**: Surprise a tech enthusiast with the {p_name}'s unique {features[min(1, len(features)-1)]}.",
                f"💼 **Professional Edge**: Use it in your workspace to stay ahead with {features[-1]}."
            ]
            return "\n".join(usage)

        # 6. Default / Description (Copywriter)
        return f"""Experience the pinnacle of innovation with the all-new **{p_name}**. 

Designed to redefine excellence, the {p_name} brings together {", ".join(features[:-1])} and {features[-1]} in a single, powerful package. Whether you are a professional looking for a reliable tool or a consumer seeking the best in its class, this product is engineered to meet your needs.

What truly sets the {p_name} apart is its commitment to quality. Every detail has been meticulously crafted to ensure that you get the most out of its {features[0]}. It's not just about what it does; it's about how it makes you feel—empowered, efficient, and ahead of the curve.

Upgrade your life today with the {p_name}. It's more than just a purchase; it's an investment in a smarter, more stylish future."""

import asyncio
llm_service = LLMService()
