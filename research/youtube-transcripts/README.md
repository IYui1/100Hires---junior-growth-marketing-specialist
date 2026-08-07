# YouTube Transcripts

One markdown file per video, named:

```
research/youtube-transcripts/<author-handle>__<video-slug>.md
```

Example: `laraacostar__how-i-built-a-linkedin-plan.md`

Each file should contain:

```markdown
# [Video Title]

- Author: Lara Acosta
- Channel: [channel name]
- Published: 2026-01-22
- URL: https://www.youtube.com/watch?v=XXXXXXXX
- Duration: 12:34

## Transcript
[full transcript text]

## Key takeaways
- [bullet]
- [bullet]
```

## How to fetch transcripts programmatically

Options, roughly in order of ease:

1. **Supadata API** (mentioned in the brief) — free tier available, takes a
   YouTube URL and returns a clean transcript as JSON. Good if you want
   Claude Code to batch-fetch multiple videos in a script.
2. **youtube-transcript-api (Python package)** — works without an API key
   for videos that have auto-generated or manual captions. Simplest for a
   local script:
   ```bash
   pip install youtube-transcript-api --break-system-packages
   ```
   ```python
   from youtube_transcript_api import YouTubeTranscriptApi
   transcript = YouTubeTranscriptApi.get_transcript("VIDEO_ID")
   ```
3. **Manual copy** from YouTube's own "Show transcript" button under a
   video, for anything the above two can't reach (private captions, some
   regions).

Whichever method you use, note it in the video's markdown file so it's
clear how the data was collected.
