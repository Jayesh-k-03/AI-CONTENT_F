import yt_dlp
import json
import os
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs

def get_video_id(url: str) -> str:
    """
    Extracts the video ID from a YouTube URL.
    """
    parsed_url = urlparse(url)
    if parsed_url.hostname == 'youtu.be':
        return parsed_url.path[1:]
    if parsed_url.hostname in ('www.youtube.com', 'youtube.com'):
        if parsed_url.path == '/watch':
            p = parse_qs(parsed_url.query)
            return p['v'][0]
        if parsed_url.path[:7] == '/embed/':
            return parsed_url.path.split('/')[2]
        if parsed_url.path[:3] == '/v/':
            return parsed_url.path.split('/')[2]
    raise ValueError(f"Could not extract video ID from URL: {url}")

def get_transcript_yt_dlp(url: str) -> str:
    """
    Fallback method to fetch transcript using yt-dlp.
    """
    ydl_opts = {
        'skip_download': True,
        'writesubtitles': True,
        'writeautomaticsub': True,
        'subtitleslangs': ['en'],
        'subtitlesformat': 'json3',
        'quiet': True,
        'no_warnings': True,
        # We can't easily write to a temp file and read it back in a clean way without filesystem access
        # but yt-dlp can return info dict.
        # However, getting the actual subtitle content usually requires writing to disk.
        # Let's try to use 'dump_single_json' and parse it if possible, but subtitles are usually separate URLs.
    }

    # Strategy: Download subtitle to a temporary filename
    import tempfile
    import uuid
    
    temp_id = str(uuid.uuid4())
    temp_filename = f"temp_sub_{temp_id}"
    
    ydl_opts['outtmpl'] = temp_filename
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Check for subtitles in info
            subtitles = info.get('subtitles') or info.get('automatic_captions')
            
            if not subtitles or 'en' not in subtitles:
                raise Exception("No English subtitles found via yt-dlp.")
            
            # If we are here, we need to actually download them.
            # We must enable download but skip the video.
            ydl.download([url])
            
            # Now look for the file. It might be temp_sub_<id>.en.json3 or similar
            # Check for files matching the pattern
            expected_file = f"{temp_filename}.en.json3"
            
            # Sometimes it might be vtt if json3 not supported, but we asked for json3
            if not os.path.exists(expected_file):
                 # Try other extensions
                 for ext in ['vtt', 'srv3', 'ttml']:
                     f = f"{temp_filename}.en.{ext}"
                     if os.path.exists(f):
                         expected_file = f
                         break
            
            if not os.path.exists(expected_file):
                raise Exception("Subtitle file not found after download.")
            
            # Read and parse
            with open(expected_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Cleanup
            try:
                os.remove(expected_file)
            except:
                pass
                
            # If JSON3
            if expected_file.endswith('.json3'):
                data = json.loads(content)
                events = data.get('events', [])
                # Extract text segments
                text_parts = []
                for event in events:
                    if 'segs' in event:
                        for seg in event['segs']:
                            if 'utf8' in seg and seg['utf8'].strip() != '\n':
                                text_parts.append(seg['utf8'])
                return " ".join(text_parts)
            else:
                # Basic cleanup for VTT/others if JSON3 failed (simple fallback)
                # This is a rough heuristic
                lines = content.splitlines()
                text_lines = [l for l in lines if '-->' not in l and l.strip() and not l.strip().isdigit() and l.strip() != 'WEBVTT']
                return " ".join(text_lines)

    except Exception as e:
        # Cleanup
        if 'expected_file' in locals() and os.path.exists(expected_file):
            os.remove(expected_file)
        raise e

def get_transcript(url: str) -> str:
    """
    Fetches the transcript for a given YouTube URL.
    Attempts to get English transcript (manual or auto-generated).
    If not available, falls back to translating the first available transcript to English.
    Returns the full text transcript.
    """
    # 1. Try youtube-transcript-api
    try:
        print("Attempting youtube-transcript-api...")
        video_id = get_video_id(url)
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        transcript = None
        try:
            transcript = transcript_list.find_transcript(['en'])
        except:
            try:
                first_transcript = next(iter(transcript_list))
                transcript = first_transcript.translate('en')
            except Exception as e:
                print(f"Translation fallback failed: {e}")
        
        if transcript:
            transcript_data = transcript.fetch()
            return " ".join([entry['text'] for entry in transcript_data])
            
    except Exception as e:
        print(f"youtube-transcript-api failed: {e}")
        # Continue to fallback
    
    # 2. Fallback to yt-dlp
    try:
        print("Attempting yt-dlp fallback...")
        return get_transcript_yt_dlp(url)
    except Exception as e:
        print(f"yt-dlp failed: {e}")
        raise Exception(f"Could not retrieve transcript via any method. Last error: {e}")
