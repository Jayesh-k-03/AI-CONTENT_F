import json
import os
from src.llm.client import call_llm
from src.utils.json_helper import parse_llm_json

def generate_platform_content(idea_data: dict) -> dict:
    """
    Generates platform-specific content for a rewritten idea.
    """
    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'prompts', 'platform_outputs.txt')
    with open(prompt_path, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    idea_context = json.dumps(idea_data, indent=2)
    full_prompt = f"{prompt_template}\n\nREWRITTEN IDEA:\n{idea_context}"

    try:
        response_text = call_llm(full_prompt, json_mode=True)
        platform_data = parse_llm_json(response_text)
        # Merge with existing data
        return {**idea_data, **platform_data}
    except Exception as e:
        print(f"Error in generate_platform_content: {e}")
        raise e
