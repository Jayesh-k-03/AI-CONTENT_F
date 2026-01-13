import json
import os
from src.llm.client import call_llm
from src.utils.json_helper import parse_llm_json

def select_best_ideas(stage1_data: dict) -> dict:
    """
    Selects the top 2 impactful ideas using Stage 2 prompt.
    """
    prompt_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'prompts', 'stage2_score.txt'))
    with open(prompt_path, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    # Convert stage1 data to string for context
    ideas_context = json.dumps(stage1_data, indent=2, ensure_ascii=False)
    
    full_prompt = f"{prompt_template}\n\nGENERATED IDEAS:\n{ideas_context}"

    try:
        response_text = call_llm(full_prompt, json_mode=True)
        parsed = parse_llm_json(response_text)
        return parsed if isinstance(parsed, dict) else {"selected_ideas": [], "not_selected": {}}
    except Exception as e:
        print(f"Error in select_best_ideas: {e}")
        raise e
