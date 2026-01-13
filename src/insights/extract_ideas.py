import json
import os
from src.llm.client import call_llm
from src.utils.json_helper import parse_llm_json

def extract_initial_ideas(text: str) -> dict:
    """
    Extracts 5 distinct key insights from the text using Stage 1 prompt.
    """
    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'prompts', 'stage1_extract.txt')
    with open(prompt_path, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    # Append the input text to the prompt
    full_prompt = f"{prompt_template}\n\nINPUT TEXT:\n{text[:15000]}" # Truncate if too long to avoid token limits

    try:
        response_text = call_llm(full_prompt, json_mode=True)
        return parse_llm_json(response_text)
    except Exception as e:
        print(f"Error in extract_initial_ideas: {e}")
        # Return a dummy structure or re-raise
        raise e
