#!/usr/bin/env python3
"""
Local server for Future News that serves the site and generates front pages on the fly.
Articles stream onto the page one at a time as Claude writes them.

Usage:
    python3 generate_server.py
    # Then visit http://localhost:3778
    # Set ANTHROPIC_API_KEY env var or put it in .env.local
"""

import http.server
import json
import os
import re
import urllib.parse

import anthropic

PORT = 3778

TRACKS = {
    "optimistic": {
        "name": "The Golden Path",
        "label": "Optimistic",
        "desc": "Technology, cooperation and human ingenuity lead humanity from climate crisis to fusion power, from Mars colonies to interstellar civilization.",
    },
    "apocalypse": {
        "name": "The Fall",
        "label": "Apocalypse",
        "desc": "Rogue A.I., pandemic, nuclear exchange — civilization collapses in a cascade of its own inventions.",
    },
    "ai-golden": {
        "name": "The Uplift",
        "label": "AI Golden Age",
        "desc": "A.I. doesn't replace us — it unleashes us. Freed from drudgery, humanity pours itself into art, science, exploration and connection.",
    },
    "ai-dystopia": {
        "name": "The Displacement",
        "label": "AI Takeover",
        "desc": "A.I. takes every job. The owners prosper. Everyone else is offered a pittance to stay quiet.",
    },
    "second-coming": {
        "name": "The Revelation",
        "label": "Second Coming",
        "desc": "It starts with anomalies — unexplained healings, shared dreams. Slowly, over centuries, the evidence builds. Something is here.",
    },
    "wrath-of-god": {
        "name": "The Reckoning",
        "label": "Wrath of God",
        "desc": "God returns — not with mercy but with judgment. The plagues are targeted, the warnings ignored.",
    },
    "good-aliens": {
        "name": "The Gift",
        "label": "Good Aliens",
        "desc": "A signal from Alpha Centauri says 'Hello, Neighbors' — and brings blueprints for clean energy, cures for disease.",
    },
    "evil-aliens": {
        "name": "The Siege",
        "label": "Evil Aliens",
        "desc": "A vast ship enters Earth orbit — silent, angular, hostile. Humanity fights for survival.",
    },
}

YEARS = ["2026","2027","2028","2029","2030","2031","2036","2041","2046","2051","2126","2526","3026"]

SYSTEM_PROMPT = """You are a front-page editor for "The New York Front Page," a fictional newspaper that imagines future front pages. You write in the style of The New York Times — authoritative, detailed, with real-sounding bylines and section references.

IMPORTANT RULES FOR CONTENT:
1. NOT every article should point in the same direction as the track theme. A real newspaper covers the whole world. Mix in:
   - Stories unrelated to the track (sports, human interest, local crime, weather, trade disputes, scientific discoveries)
   - Skeptical or dissenting voices who push back on the dominant narrative
   - Mundane everyday life that continues regardless of the big story
   - Consequences and complications, not just the theme repeated

2. REAL WORLD CONTINUITY: The scenario diverges from the real world starting in 2026. Address what happens to:
   - Current wars (Russia-Ukraine, Middle East conflicts) — how do they end in this scenario?
   - Climate change — does it get solved, ignored, superseded?
   - Major political figures (Trump, etc.) — what becomes of them?
   - Technology trends (AI, social media, electric vehicles)
   - The economy, inequality, housing
   These don't need to dominate, but they should appear naturally as a real newspaper would cover them.

3. Vary the tone: some articles are grave, some are wry, some are tender, some are just news.

4. Use specific details: names, numbers, places, dates. Make it feel reported, not summarized.

OUTPUT FORMAT:
Generate the page content as a sequence of ARTICLE BLOCKS. Each block is a self-contained HTML snippet.
Wrap each article in <!-- ARTICLE --> and <!-- /ARTICLE --> comment markers so the streaming client can detect complete articles.

Generate articles in this order:
1. The LEAD story (wide-banner div)
2. Col-left secondary headline with summary
3. Col-left tertiary headline(s)
4. Col-center secondary headline with summary
5. The pullquote
6. The index box (4 items)
7. Col-center New York local story
8. Col-right secondary headline with summary
9. Col-right tertiary headline(s)
10. Bottom grid (4 small items)

Use the exact CSS classes from the example. Do NOT include the masthead, prev-next, or script tags — only the content between the masthead and prev-next div."""

def get_api_key():
    key = os.environ.get("ANTHROPIC_API_KEY")
    if key:
        return key
    env_path = os.path.join(os.path.dirname(__file__), ".env.local")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if line.startswith("ANTHROPIC_API_KEY="):
                    return line.split("=", 1)[1].strip().strip("'\"")
    return None


def build_prompt(track_slug, year, direction="", existing_html=""):
    track = TRACKS.get(track_slug, {})
    year_idx = YEARS.index(year) if year in YEARS else -1

    prev_years = YEARS[:year_idx] if year_idx > 0 else []
    next_years = YEARS[year_idx+1:] if year_idx < len(YEARS)-1 else []

    prompt = f"""Generate a front page for:
Track: {track.get('name', track_slug)} — {track.get('desc', '')}
Year: {year} (December 31)

Timeline position: This is year page {year_idx+1} of {len(YEARS)}.
Previous years in this track: {', '.join(prev_years) if prev_years else 'None (this is the first)'}
Future years: {', '.join(next_years) if next_years else 'None (this is the last)'}

"""
    if direction:
        prompt += f"EDITORIAL DIRECTION: {direction}\n\n"

    if existing_html and len(existing_html) > 200:
        prompt += f"The page currently has this content (which may be a stub or a previous generation — use as seed ideas but don't just repeat it):\n\n{existing_html}\n\n"

    prompt += """Remember:
- Mix the track theme with unrelated real-world news, skeptics, human interest, and everyday life
- Address real-world continuity (wars, climate, politics, tech) naturally
- Use specific names, numbers, places
- Write 12-16 articles total across all sections
- Each article in <!-- ARTICLE --> / <!-- /ARTICLE --> markers
- Output ONLY the article HTML blocks, no boilerplate"""

    return prompt


def read_existing_page(track_slug, year):
    page_path = os.path.join(os.path.dirname(__file__), track_slug, f"{year}.html")
    if os.path.exists(page_path):
        with open(page_path) as f:
            return f.read()
    return ""


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.dirname(__file__) or ".", **kwargs)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/generate":
            self.handle_generate(parsed)
            return

        super().do_GET()

    def handle_generate(self, parsed):
        params = urllib.parse.parse_qs(parsed.query)
        track = params.get("track", [""])[0]
        year = params.get("year", [""])[0]
        direction = params.get("direction", [""])[0]

        if not track or not year:
            self.send_error(400, "Missing track or year")
            return

        api_key = get_api_key()
        if not api_key:
            self.send_error(500, "No ANTHROPIC_API_KEY found")
            return

        existing = read_existing_page(track, year)
        prompt = build_prompt(track, year, direction, existing)

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        client = anthropic.Anthropic(api_key=api_key)

        try:
            buffer = ""
            with client.messages.stream(
                model="claude-sonnet-4-20250514",
                max_tokens=8000,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            ) as stream:
                for text in stream.text_stream:
                    buffer += text
                    # Check for complete articles
                    while "<!-- /ARTICLE -->" in buffer:
                        end_idx = buffer.index("<!-- /ARTICLE -->") + len("<!-- /ARTICLE -->")
                        article = buffer[:end_idx]
                        buffer = buffer[end_idx:]

                        # Extract just the HTML between the markers
                        match = re.search(
                            r"<!-- ARTICLE -->(.*?)<!-- /ARTICLE -->",
                            article,
                            re.DOTALL,
                        )
                        if match:
                            html = match.group(1).strip()
                            event_data = json.dumps({"type": "article", "html": html})
                            self.wfile.write(f"data: {event_data}\n\n".encode())
                            self.wfile.flush()

            # Send any remaining buffer as final content
            if buffer.strip():
                match = re.search(
                    r"<!-- ARTICLE -->(.*?)<!-- /ARTICLE -->",
                    buffer,
                    re.DOTALL,
                )
                if match:
                    html = match.group(1).strip()
                    event_data = json.dumps({"type": "article", "html": html})
                    self.wfile.write(f"data: {event_data}\n\n".encode())
                    self.wfile.flush()

            # Signal done
            self.wfile.write(f"data: {json.dumps({'type': 'done'})}\n\n".encode())
            self.wfile.flush()

        except Exception as e:
            error_data = json.dumps({"type": "error", "message": str(e)})
            self.wfile.write(f"data: {error_data}\n\n".encode())
            self.wfile.flush()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/save":
            self.handle_save()
            return

        self.send_error(404)

    def handle_save(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        track = body.get("track", "")
        year = body.get("year", "")
        html = body.get("html", "")

        if not track or not year or not html:
            self.send_error(400, "Missing track, year, or html")
            return

        page_path = os.path.join(os.path.dirname(__file__) or ".", track, f"{year}.html")
        with open(page_path, "w") as f:
            f.write(html)

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"ok": True}).encode())


if __name__ == "__main__":
    print(f"Starting Future News generator at http://localhost:{PORT}")
    print("Set ANTHROPIC_API_KEY env var or add it to .env.local")
    server = http.server.HTTPServer(("", PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()
