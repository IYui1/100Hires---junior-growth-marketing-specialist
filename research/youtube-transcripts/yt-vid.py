import os
import re
from datetime import date
from urllib.parse import urlparse, parse_qs

from youtube_transcript_api import YouTubeTranscriptApi

VIDEOS = [
    ("Justin Welsh", "justinwelsh", "https://youtu.be/v6IF-lVuvbs"),
    ("Justin Welsh", "justinwelsh", "https://youtu.be/0UxQbhaoMlQ"),
    ("Justin Welsh", "justinwelsh", "https://youtu.be/GTQXn3MxU0I"),
    ("Lara Acosta", "laraacostar", "https://youtu.be/9QiqofqNHq8"),
    ("Lara Acosta", "laraacostar", "https://youtu.be/Ug5Np7RNX7A"),
    ("Lara Acosta", "laraacostar", "https://youtu.be/WLxbYHYKasI"),
    ("Adam Robinson", "retentionadam", "https://youtu.be/aaBZ3f5TViQ"),
    ("Adam Robinson", "retentionadam", "https://youtu.be/r47Q4Cfit5s"),
    ("Adam Robinson", "retentionadam", "https://youtu.be/kS9ii5vYbOM"),
    ("Richard van der Blom", "RichardvanderBlom", "https://youtu.be/nmPGcQvDnEg"),
    ("Richard van der Blom", "RichardvanderBlom", "https://youtu.be/_3r3QksqaiA"),
    ("Amelia Sordell", "Amelia Sordell", "https://youtu.be/QPMezLwGK5o"),
    ("Erin Balsa", "Erin Balsa", "https://youtu.be/gNiSwCPFhfw"),
    ("Katelyn Bourgoin", "Katelyn Bourgoin", "https://youtu.be/UvAfRMdjP1I"),
    ("Devin Reed", "Devin Reed", "https://youtu.be/LCSwdKs_tkA"),
    ("Dharmesh Shah", "Dharmesh Shah", "https://youtu.be/R5MKxU5biPo"),
    ("Josh Sanders", "Josh Sanders", "https://youtu.be/KfgNGAulEl0"),
]

OUTPUT_DIR = os.path.join("research", "youtube-transcripts")


def extract_video_id(url: str) -> str:
    """Pull the 11-char video ID out of any common YouTube URL format."""
    parsed = urlparse(url)
    if parsed.hostname in ("youtu.be",):
        return parsed.path.lstrip("/")
    if parsed.hostname and "youtube.com" in parsed.hostname:
        qs = parse_qs(parsed.query)
        if "v" in qs:
            return qs["v"][0]
        # handles /shorts/<id> or /embed/<id>
        match = re.search(r"/(shorts|embed)/([A-Za-z0-9_-]{11})", parsed.path)
        if match:
            return match.group(2)
    raise ValueError(f"Could not extract video ID from URL: {url}")


def slugify(video_id: str) -> str:
    return video_id


def fetch_and_write(author: str, handle: str, url: str):
    video_id = extract_video_id(url)
    filename = f"{handle}__{slugify(video_id)}.md"
    filepath = os.path.join(OUTPUT_DIR, filename)

    if os.path.exists(filepath):
        print(f"  [skip] {filename} already exists")
        return

    try:
        api = YouTubeTranscriptApi()
        fetched_transcript = api.fetch(video_id)
    except Exception as e:
        print(f"  [error] Could not fetch transcript for {url}: {e}")
        print(f"          -> grab this one manually and add it to {OUTPUT_DIR}/")
        return

    full_text = " ".join(snippet.text for snippet in fetched_transcript)

    content = f"""# {author} — YouTube video ({video_id})

- Author: {author}
- URL: {url}
- Collected: {date.today().isoformat()}
- Collection method: youtube-transcript-api (automated)

## Transcript

{full_text}

## Key takeaways
- [ ] fill in after reading/skimming the transcript
- [ ]
"""

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"  [ok] wrote {filename} ({len(full_text.split())} words)")


def main():
    print(f"Fetching {len(VIDEOS)} video(s)...\n")
    for author, handle, url in VIDEOS:
        print(f"{author}: {url}")
        fetch_and_write(author, handle, url)
    print("\nDone. Review the 'Key takeaways' sections and fill them in by hand.")


if __name__ == "__main__":
    main()