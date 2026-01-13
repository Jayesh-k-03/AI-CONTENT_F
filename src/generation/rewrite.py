import json
import os
from src.llm.client import call_llm
from src.utils.json_helper import parse_llm_json

def rewrite_idea(idea_data: dict) -> dict:
    """
    Rewrites a single idea using the personal voice prompt.
    """
    prompt_path = os.path.join(os.path.dirname(__file__), '..', 'prompts', 'rewrite_personal.txt')
    with open(prompt_path, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    idea_context = json.dumps(idea_data, indent=2)
    full_prompt = f"{prompt_template}\n\nIDEA TO REWRITE:\n{idea_context}"

    try:
        response_text = call_llm(full_prompt, json_mode=True)
        rewritten_data = parse_llm_json(response_text)
        # Merge with original data
        return {**idea_data, **rewritten_data}
    except Exception as e:
        print(f"Error in rewrite_idea: {e}")
        raise e
