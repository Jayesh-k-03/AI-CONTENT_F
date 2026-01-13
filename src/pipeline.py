from src.insights.extract_ideas import extract_initial_ideas
from src.insights.select_top2 import select_best_ideas
from src.generation.rewrite import rewrite_idea
from src.generation.platforms import generate_platform_content

def run_funnel(text: str):
    """
    Runs the full content funnel pipeline.
    """
    # Stage 1: Extraction
    print("Stage 1: Extracting ideas...")
    stage1_output = extract_initial_ideas(text)
    
    # Stage 2: Selection
    print("Stage 2: Selecting top ideas...")
    stage2_output = select_best_ideas(stage1_output)
    
    # Get the selected idea numbers
    selected_indices = [item['idea_number'] for item in stage2_output.get('selected_ideas', [])]
    
    # Filter full idea objects from stage 1
    selected_ideas_data = []
    for idea in stage1_output.get('all_ideas', []):
        if str(idea.get('idea_number')) in [str(i) for i in selected_indices]:
             # Find the reason from stage 2
             reason = next((item['reason'] for item in stage2_output['selected_ideas'] if str(item['idea_number']) == str(idea.get('idea_number'))), "")
             idea_with_reason = {**idea, "selection_reason": reason}
             selected_ideas_data.append(idea_with_reason)
    
    # Process selected ideas (Rewrite & Platform)
    print("Stage 3 & 4: Rewriting and Generating Platform Content...")
    final_selected_ideas = []
    for idea in selected_ideas_data:
        # Rewrite
        rewritten = rewrite_idea(idea)
        # Platform
        platform_ready = generate_platform_content(rewritten)
        final_selected_ideas.append(platform_ready)
        
    return {
        "stage1": stage1_output,
        "stage2": stage2_output,
        "final_output": final_selected_ideas
    }
