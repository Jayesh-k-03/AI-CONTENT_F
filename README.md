# AI Content Funnel

AI-powered pipeline that extracts insights from a YouTube video or PDF, selects the top ideas, rewrites them in your personal voice, and generates platform-ready content — all in a Streamlit app.

## Features
- Input sources: YouTube URL or PDF upload
- Stage 1: Extract 5 ideas with source attribution
- Stage 2: Select top 2 ideas with brief reasons
- Stage 3: Rewrite in personal voice
- Stage 4: Generate Twitter/X, LinkedIn, and video script content
- Clean dashboard + raw JSON outputs

<img width="1919" height="862" alt="image" src="https://github.com/user-attachments/assets/4428ba7e-616c-475e-8f19-9a85b9fd6097" />

<img width="1919" height="801" alt="image" src="https://github.com/user-attachments/assets/9c804b2a-1a86-4874-b30e-5279ac545d6d" />



## Quick Start (Windows)
1. Create and activate a virtual environment:
   ```
   python -m venv env
   .\env\Scripts\activate
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Configure your Anthropic API key in `.env`:
   ```
   ANTHROPIC_API_KEY=your_key_here
   ```
4. Run the app:
   ```
   streamlit run src/app.py
   ```

## Configuration
- Environment variables loaded via `python-dotenv` from `.env`
- Required:
  - `ANTHROPIC_API_KEY`: Anthropic Claude API key
- Important: Do not commit `.env` to Git (already ignored by `.gitignore`)

## Usage
- Choose “YouTube Video” or “PDF Document”
- For YouTube: paste the URL; transcript loads automatically (with fallback to `yt-dlp`)
- For PDF: upload the file; text is extracted and stored in session state
- Click “Run Pipeline” to execute stages and view results

## Project Structure
```
src/
  app.py                  # Streamlit UI
  pipeline.py             # Orchestrates stages
  inputs/                 # youtube, pdf loaders
  insights/               # stage1 extract, stage2 select
  generation/             # rewrite + platform outputs
  prompts/                # text prompts for each stage
  llm/                    # Anthropic client wrapper
  utils/                  # JSON parsing, validators, formatting
outputs/
  sample_output.json      # Example output
```

Key files:
- [app.py](file:///d:/Project-8/ai-content-funnel/src/app.py)
- [pipeline.py](file:///d:/Project-8/ai-content-funnel/src/pipeline.py)
- [client.py](file:///d:/Project-8/ai-content-funnel/src/llm/client.py)
- [extract_ideas.py](file:///d:/Project-8/ai-content-funnel/src/insights/extract_ideas.py)
- [select_top2.py](file:///d:/Project-8/ai-content-funnel/src/insights/select_top2.py)

## Security Notes
- Secrets live only in `.env`; never hardcode or commit keys
- Avoid exposing API keys in UI; keys are read from environment

## Troubleshooting
- Missing API key: ensure `.env` contains `ANTHROPIC_API_KEY`
- YouTube transcript issues: the app falls back to `yt-dlp` if `youtube-transcript-api` fails
- JSON parsing errors: LLM responses are cleaned via `utils/json_helper.py`

## License
Specify your license here (e.g., MIT) and include a `LICENSE` file if applicable.

