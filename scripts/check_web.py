import time
import urllib.robotparser
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

USER_AGENT = "ESG-Research-Bot/0.1 (student project)"

CANDIDATES = [
    "https://www.wipro.com/sustainability/",
    "https://www.tatasteel.com/sustainability/",
]

for url in CANDIDATES:
    print("=" * 70)
    print("URL:", url)
    parts = urlparse(url)
    robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"

    # 1. Check robots.txt
    rp = urllib.robotparser.RobotFileParser()
    try:
        r = requests.get(robots_url, headers={"User-Agent": USER_AGENT}, timeout=20)
        print("robots.txt status:", r.status_code)
        if r.status_code == 200:
            rp.parse(r.text.splitlines())
            allowed = rp.can_fetch(USER_AGENT, url)
        else:
            allowed = True   # no robots.txt means no stated restriction
    except Exception as e:
        print("robots.txt error:", e)
        allowed = False
    print("Allowed by robots.txt:", allowed)
    if not allowed:
        print("SKIP: do not scrape this page.")
        continue

    # 2. Polite fetch
    time.sleep(2)
    try:
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
        print("Page status:", resp.status_code)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            text = " ".join(soup.get_text(" ").split())
            print("Title:", soup.title.string.strip() if soup.title and soup.title.string else None)
            print("Text length:", len(text), "characters")
            print("Preview:", text[:200])
    except Exception as e:
        print("Fetch error:", e)
        