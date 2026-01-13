import json
import re

def parse_llm_json(text: str) -> dict | list:
    """
    Parses JSON returned by an LLM, handling markdown code blocks and potential errors.
    """
    # Remove markdown code blocks
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    
    # Strip whitespace
    text = text.strip()
    
    try:
        # strict=False allows control characters inside strings (e.g. newlines)
        return json.loads(text, strict=False)
    except json.JSONDecodeError as e:
        # Fallback: Try to find the first '{' and last '}'
        try:
            start = text.find('{')
            end = text.rfind('}')
            if start != -1 and end != -1:
                json_str = text[start:end+1]
                return json.loads(json_str, strict=False)
        except:
            pass
        # Raise the original error if fallback fails
        raise e
