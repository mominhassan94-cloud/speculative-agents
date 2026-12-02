"""Slower REAL read-only tools: fetching whole Wikipedia articles (0.5 to 1.7 MB of HTML each).

We timed a dozen public APIs on Dec 2: almost all answer in 0.2 to 0.6 s (Crossref, OpenAlex, PubMed, Wikidata search,
Open Library). Fetching a full article through Wikipedia's parse API is the real tool that takes seconds (about 0.7 to 7 s
depending on the page and Wikipedia's cache), which is what a browsing agent's "fetch this page" tool does.

Same Tool interface as real_tools.py. GET requests only, no personal data.
"""
import html
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import real_tools
from exp_real_tools import RTask, wiki_plan
from real_tools import _CTX, UA, _S, _mk, REAL_TOOLS


RATE_LIMITED = []            # one entry per HTTP 429 seen (runs that hit any are flagged and can be excluded)
_rl_lock = threading.Lock()


def _get_polite(url):
    """GET JSON; on HTTP 429 wait for Retry-After (max 8 s) and retry. Never bypasses the cache or the limit."""
    last = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20, context=_CTX) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 429:
                with _rl_lock:
                    RATE_LIMITED.append(time.time())
                time.sleep(min(float(e.headers.get("retry-after", 4)), 8))
            else:
                time.sleep(0.5)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last = e
            time.sleep(0.5)
    return {"error": f"request failed: {last}"}


def _plain(fragment):
    fragment = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fragment, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def wiki_fetch_page(title):
    """Fetch a whole article (full HTML), return a compact digest: intro, section names, size."""
    q = urllib.parse.urlencode({"action": "parse", "page": title, "prop": "text", "format": "json", "redirects": 1})
    d = _get_polite("https://en.wikipedia.org/w/api.php?" + q)
    page = (d.get("parse") or {})
    body = (page.get("text") or {}).get("*")
    if not body:
        return {"error": f"page not found: {title}"}
    paras = [_plain(p) for p in re.findall(r"<p>(.*?)</p>", body, flags=re.S)]
    intro = next((p for p in paras if len(p) > 80), "")
    sections = [re.sub(r"_", " ", s) for s in re.findall(r'<h2[^>]*id="([^"]+)"', body)]
    return {"title": page.get("title", title), "intro": intro[:300], "sections": sections[:8],
            "section_count": len(sections), "article_kb": round(len(body) / 1024)}


SLOW_TOOLS = {
    "wiki_search": REAL_TOOLS["wiki_search"],
    "wiki_fetch_page": _mk("wiki_fetch_page", wiki_fetch_page, 2.0,
                           "Fetch the FULL Wikipedia article for an exact page title. Returns the intro, the section "
                           "names and the article size.", {"title": _S}),
}

SLOW_TASKS = [
    RTask("slow_two_cities", "Search Wikipedia for 'Denver' and for 'Seattle', fetch the full article of the top result for "
          "each, and tell me how many sections each article has.", wiki_plan(["Denver", "Seattle"]), ("Denver", "Seattle")),
    RTask("slow_two_mountains", "Search Wikipedia for 'Mount Rainier' and for 'Mount Hood', fetch the full article of the top "
          "result for each, and give me the first section name of each.", wiki_plan(["Mount Rainier", "Mount Hood"]),
          ("Rainier", "Hood")),
    RTask("slow_llm", "Search Wikipedia for 'Large language model', fetch the full article of the top result, and name its "
          "first three sections.", wiki_plan(["Large language model"]), ("language model",)),
    RTask("slow_hubble_top2", "Search Wikipedia for 'Hubble Space Telescope' and fetch the full articles of the top 2 results; "
          "tell me how many sections each has.", wiki_plan(["Hubble Space Telescope"], 2), ("Hubble",)),
]
