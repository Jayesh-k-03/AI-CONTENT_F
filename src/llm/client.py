import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
API_URL = "https://api.anthropic.com/v1/messages"

def call_llm(prompt: str, system_prompt: str = "You are a helpful AI assistant.", model: str = "claude-3-haiku-20240307", json_mode: bool = False) -> str:
    """
    Calls the Anthropic API with the given prompt.
    """
    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY not found in environment variables.")

    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }

    # Ensure system prompt reinforces JSON if needed
    if json_mode:
        system_prompt += " Output ONLY valid JSON."

    payload = {
        "model": model,
        "max_tokens": 4096,
        "system": system_prompt,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data["content"][0]["text"]
    except requests.exceptions.RequestException as e:
        print(f"Error calling LLM: {e}")
        if 'response' in locals() and response:
             print(f"Response content: {response.text}")
        raise e
