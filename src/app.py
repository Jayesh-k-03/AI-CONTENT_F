import streamlit as st
import os
import sys

# Add the project root directory to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dotenv import load_dotenv
from src.inputs.youtube import get_transcript
from src.inputs.pdf_loader import extract_text_from_pdf
from src.pipeline import run_funnel
import json

# Load environment variables
load_dotenv()

st.set_page_config(page_title="AI Content Funnel", layout="wide")

st.title("AI Content Funnel 🚀")
st.markdown("Extract insights from video/PDF and create a content funnel.")

# Input Section
st.header("1. Input Source")
input_type = st.radio("Select Input Type", ["YouTube Video", "PDF Document"])

input_text = ""

if input_type == "YouTube Video":
    youtube_url = st.text_input("Enter YouTube URL")
    if youtube_url:
        st.info("Transcript will be loaded automatically when you run the pipeline.")

elif input_type == "PDF Document":
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
    if uploaded_file:
        with st.spinner("Extracting text..."):
            try:
                input_text = extract_text_from_pdf(uploaded_file)
                st.session_state['pdf_text'] = input_text # Store in session state
                st.success("PDF text extracted successfully!")
                st.expander("View Text").text(input_text[:1000] + "...")
            except Exception as e:
                st.error(f"Error extracting PDF: {e}")

# Process Section
st.header("2. Generate Content Funnel")
if st.button("Run Pipeline"):
    # Check inputs
    text_to_process = ""
    
    if input_type == "YouTube Video":
        if not youtube_url:
            st.error("Please enter a YouTube URL.")
            st.stop()
        
        with st.spinner("Fetching transcript automatically..."):
            try:
                text_to_process = get_transcript(youtube_url)
                st.success("Transcript loaded!")
            except Exception as e:
                st.error(f"Failed to load transcript: {e}")
                st.stop()
                
    elif input_type == "PDF Document":
        if 'pdf_text' in st.session_state:
            text_to_process = st.session_state['pdf_text']
        else:
            st.error("Please upload a PDF first.")
            st.stop()
    
    if text_to_process:
        with st.spinner("Running AI Pipeline (Claude Haiku)... (This may take a minute)"):
            try:
                results = run_funnel(text_to_process)
                
                # --- Dashboard View ---
                st.header("📊 Content Funnel Overview")
                
                stage1 = results['stage1']
                stage2 = results['stage2']
                final = results['final_output']
                
                # Attribution
                attr = stage1.get('source_attribution', {})
                st.subheader(f"Source: {attr.get('speaker_name', 'Unknown')}, {attr.get('title', '')}")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### STAGE 1: All 5 Ideas Extracted")
                    for idea in stage1.get('all_ideas', []):
                        st.markdown(f"**Idea #{idea.get('idea_number')}: {idea.get('title')}**")
                
                with col2:
                    st.markdown("### STAGE 2: Top 2 Selected ⭐")
                    for item in stage2.get('selected_ideas', []):
                         st.markdown(f"**✓ Idea #{item.get('idea_number')}**")
                         st.markdown(f"*Reason: {item.get('reason')}*")
                    
                    st.markdown("### Not Selected")
                    not_sel = stage2.get('not_selected', {})
                    st.markdown(f"Ideas {', '.join(map(str, not_sel.get('idea_numbers', [])))}")
                    st.markdown(f"*Reason: {not_sel.get('reason')}*")

                st.divider()

                # --- Detailed View ---
                st.header("📝 Final Content Package (Top 2)")
                
                tabs = st.tabs([f"Idea #{item.get('idea_number')}" for item in final])
                
                for i, tab in enumerate(tabs):
                    idea = final[i]
                    with tab:
                        st.markdown(f"## {idea.get('title')}")
                        st.caption(f"Themes: {', '.join(idea.get('key_themes', []))}")
                        
                        st.markdown("### 🔄 Rewritten Message (Personal Voice)")
                        st.info(idea.get('rewritten_message'))
                        
                        st.markdown("### 💡 Practical Example")
                        st.write(idea.get('practical_example'))
                        
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.markdown("### 🎣 Hook")
                            st.write(idea.get('hook'))
                        with col_b:
                            st.markdown("### 📣 Call to Action")
                            st.write(idea.get('call_to_action'))
                        
                        st.markdown("### 📱 Platform Adaptations")
                        
                        platforms = idea.get('platform_adaptations', {})
                        
                        with st.expander("Twitter / X"):
                            st.markdown("**With Attribution:**")
                            st.code(platforms.get('twitter', {}).get('with_attribution', ''))
                            st.markdown("**Own Voice:**")
                            st.code(platforms.get('twitter', {}).get('own_voice', ''))
                            
                        with st.expander("LinkedIn"):
                            st.write(platforms.get('linkedin', ''))
                            
                        with st.expander("Video Script"):
                            st.write(platforms.get('video_script', ''))

                # --- JSON Outputs ---
                st.divider()
                with st.expander("View Raw JSON Outputs"):
                    st.json(results)

            except Exception as e:
                st.error(f"An error occurred: {e}")
                import traceback
                st.text(traceback.format_exc())
