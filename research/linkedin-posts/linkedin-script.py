import os
import sys
import requests

EXPERTS = [
    "justinwelsh", "laraacostar", "retentionadam", "richardvanderblom",
    "ameliasordell", "erinbalsa", "katebour", "sam-browne",
    "devinreed", "dharmesh"
]

RAPIDAPI_KEY = os.environ.get("RAPIDAPI_KEY")
API_HOST = "linkedin-data-api.p.rapidapi.com"
API_URL = f"https://{API_HOST}/get-profile-posts"


class FetchError(Exception):
    """Raised when a profile's posts can't be fetched from the live API."""


def fetch_and_save_posts():
    if not RAPIDAPI_KEY:
        sys.exit(
            "ERROR: RAPIDAPI_KEY environment variable is not set.\n"
            "Run: export RAPIDAPI_KEY=your_key_here\n"
            "(Get a key from https://rapidapi.com — never hardcode it here.)"
        )

    base_dir = "research/linkedin-posts"
    print("Starting LinkedIn data collection via LinkedIn Data API...")

    headers = {
        "x-rapidapi-key": RAPIDAPI_KEY,
        "x-rapidapi-host": API_HOST,
    }

    failures = []

    for expert in EXPERTS:
        print(f"\nProcessing expert: {expert}...")
        author_dir = os.path.join(base_dir, expert)
        os.makedirs(author_dir, exist_ok=True)

        try:
            posts_data = fetch_posts_for(expert, headers)
        except FetchError as e:
            print(f"   FAILED: {e}")
            failures.append(expert)
            continue

        for index, post in enumerate(posts_data[:5]):
            post_text = post.get("text") or post.get("commentary")
            post_date = post.get("postDate")

            if not post_text or not post_date:
                print(f"   SKIPPED post {index}: missing text or date in API response")
                continue

            filename = f"post-{post_date}.md"
            filepath = os.path.join(author_dir, filename)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"# LinkedIn Post by {expert.replace('-', ' ').title()}\n")
                f.write(f"- **Source Author:** {expert}\n")
                f.write("- **Extraction Method:** Live API (linkedin-data-api via RapidAPI)\n")
                f.write(f"- **Post Date/ID:** {post_date}\n\n")
                f.write("---\n\n")
                f.write(f"{post_text}\n")

            print(f"   Saved: {filename}")

    if failures:
        print(f"\n{len(failures)} expert(s) could not be fetched: {', '.join(failures)}")
        print("No placeholder files were written for them. Fetch these manually")
        print("(e.g. copy the post text and date directly from LinkedIn) instead")
        print("of re-running this script against a rate-limited API.")
    else:
        print("\nAll experts fetched successfully.")


def fetch_posts_for(expert, headers):
    """Fetch posts for one expert. Raises FetchError on any failure —
    never returns fabricated data."""
    querystring = {"username": expert, "start": "0"}

    try:
        response = requests.get(API_URL, headers=headers, params=querystring, timeout=15)
    except requests.RequestException as e:
        raise FetchError(f"network error: {e}")

    if response.status_code != 200:
        raise FetchError(f"API returned status {response.status_code}")

    try:
        json_resp = response.json()
    except ValueError:
        raise FetchError("API response was not valid JSON")

    if not isinstance(json_resp, dict):
        raise FetchError("unexpected API response shape (not a dict)")

    posts_data = json_resp.get("data")
    if not posts_data or not isinstance(posts_data, list):
        raise FetchError("API response had no usable 'data' list (rate limit or restricted profile?)")

    return posts_data


if __name__ == "__main__":
    fetch_and_save_posts()
