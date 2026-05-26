import os
import json
import logging
from typing import Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class LLMProvider:
    """Multi-provider LLM service with automatic fallback.
    
    Provider order: Groq -> OpenRouter -> OpenAI -> Gemini
    If one fails, the next is tried automatically.
    """

    def __init__(self):
        self.providers = self._build_provider_list()

    def _build_provider_list(self) -> list:
        providers = []

        # Groq
        groq_key = os.getenv("GROQ_API_KEY", "").strip()
        if groq_key:
            providers.append({
                "name": "groq",
                "key": groq_key,
                "model": os.getenv("GROQ_MODEL", "llama3-70b-8192"),
            })

        # OpenRouter — multiple free models for fallback
        or_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        if or_key:
            models_str = os.getenv(
                "OPENROUTER_MODELS",
                "meta-llama/llama-3-8b-instruct:free,"
                "mistralai/mistral-7b-instruct:free,"
                "google/gemma-2-9b-it:free,"
                "openchat/openchat-7b:free,"
                "huggingfaceh4/zephyr-7b-beta:free,"
                "nousresearch/nous-hermes-2-mistral-7b-dpo:free,"
                "qwen/qwen-2-7b-instruct:free,"
                "microsoft/phi-3-mini-128k-instruct:free,"
                "meta-llama/llama-3.1-8b-instruct:free,"
                "liquid/lfm-40b:free"
            )
            or_models = [m.strip() for m in models_str.split(",") if m.strip()]
            for model in or_models:
                providers.append({
                    "name": "openrouter",
                    "key": or_key,
                    "model": model,
                })

        # OpenAI
        openai_key = os.getenv("OPENAI_API_KEY", "").strip()
        if openai_key:
            providers.append({
                "name": "openai",
                "key": openai_key,
                "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            })

        # Gemini
        gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
        if gemini_key:
            providers.append({
                "name": "gemini",
                "key": gemini_key,
                "model": os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
            })

        return providers

    async def _call_groq(self, key: str, model: str, system_prompt: str, user_prompt: str) -> str:
        from groq import Groq
        client = Groq(api_key=key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=4096,
        )
        return response.choices[0].message.content

    async def _call_openrouter(self, key: str, model: str, system_prompt: str, user_prompt: str) -> str:
        import httpx
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://scholarship-finder.app",
                    "X-Title": "AI Scholarship Finder",
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.7,
                    "max_tokens": 4096,
                },
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    async def _call_openai(self, key: str, model: str, system_prompt: str, user_prompt: str) -> str:
        from openai import OpenAI
        client = OpenAI(api_key=key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=4096,
        )
        return response.choices[0].message.content

    async def _call_gemini(self, key: str, model: str, system_prompt: str, user_prompt: str) -> str:
        import google.generativeai as genai
        genai.configure(api_key=key)
        gen_model = genai.GenerativeModel(
            model_name=model,
            system_instruction=system_prompt,
        )
        response = gen_model.generate_content(
            user_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=4096,
            ),
        )
        return response.text

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Try each provider in order until one succeeds."""
        if not self.providers:
            raise RuntimeError("No LLM providers configured. Set at least one API key in .env")

        last_error = None
        for provider in self.providers:
            name = provider["name"]
            key = provider["key"]
            model = provider["model"]
            try:
                logger.info(f"Trying LLM provider: {name} with model: {model}")
                if name == "groq":
                    result = await self._call_groq(key, model, system_prompt, user_prompt)
                elif name == "openrouter":
                    result = await self._call_openrouter(key, model, system_prompt, user_prompt)
                elif name == "openai":
                    result = await self._call_openai(key, model, system_prompt, user_prompt)
                elif name == "gemini":
                    result = await self._call_gemini(key, model, system_prompt, user_prompt)
                else:
                    continue
                logger.info(f"Success with provider: {name} ({model})")
                return result
            except Exception as e:
                last_error = e
                logger.warning(f"Provider {name} ({model}) failed: {e}")
                continue

        raise RuntimeError(f"All LLM providers failed. Last error: {last_error}")

    async def generate_json(self, system_prompt: str, user_prompt: str) -> dict:
        """Generate and parse JSON response, with fallback on parse failure."""
        raw = await self.generate(system_prompt, user_prompt)
        # Strip markdown code fences if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # Remove first and last lines (code fences)
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            # Try to extract JSON from the response
            start = cleaned.find("{")
            end = cleaned.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    return json.loads(cleaned[start:end])
                except json.JSONDecodeError:
                    pass
            # Try array
            start = cleaned.find("[")
            end = cleaned.rfind("]") + 1
            if start != -1 and end > start:
                try:
                    return json.loads(cleaned[start:end])
                except json.JSONDecodeError:
                    pass
            logger.error(f"Failed to parse JSON from LLM response: {raw[:200]}")
            raise ValueError("LLM returned invalid JSON")


# Singleton
llm_provider = LLMProvider()
