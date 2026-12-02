"""Four REAL read-only tools (no account or key): Open-Meteo for weather, Wikipedia for search and page text.

Same Tool interface as mock_tools.py, so the runtime, cache, safety gate and guessers work unchanged.
Only GET requests, only fixed public endpoints, a generic User-Agent, no personal data in any request.
"""
import json
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from mock_tools import Tool

try:
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())   # python.org builds on macOS ship no root certs
except ImportError:
    _CTX = ssl.create_default_context()

UA = "speculative-agents-class-project/0.1"
TIMEOUT_S = 10
CALL_LOG = []            # (tool, seconds) for every real network call, reset by the experiment per run
_log_lock = threading.Lock()


def _get(url):
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=TIMEOUT_S, context=_CTX) as r:
                return json.loads(r.read().decode())
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last = e
            time.sleep(0.5 * (attempt + 1))
    return {"error": f"request failed: {last}"}


def _timed(name, fn):
    def wrapped(**kwargs):
        t = time.perf_counter()
        try:
            return fn(**kwargs)
        finally:
            with _log_lock:
                CALL_LOG.append((name, round(time.perf_counter() - t, 4)))
    return wrapped


def geocode_city(name):
    d = _get("https://geocoding-api.open-meteo.com/v1/search?" + urllib.parse.urlencode({"name": name, "count": 1}))
    r = (d.get("results") or [None])[0]
    if not r:
        return {"error": f"city not found: {name}"}
    return {"name": r["name"], "country": r.get("country", ""), "lat": round(r["latitude"], 2), "lon": round(r["longitude"], 2)}


def get_forecast(lat, lon):
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "daily": "temperature_2m_max",
                                "forecast_days": 3, "timezone": "auto"})
    d = _get("https://api.open-meteo.com/v1/forecast?" + q)
    if "daily" not in d:
        return {"error": "forecast unavailable"}
    return {"days": [{"date": a, "max_c": b} for a, b in zip(d["daily"]["time"], d["daily"]["temperature_2m_max"])]}


def wiki_search(query):
    q = urllib.parse.urlencode({"action": "query", "list": "search", "srsearch": query, "format": "json", "srlimit": 3})
    d = _get("https://en.wikipedia.org/w/api.php?" + q)
    hits = (d.get("query") or {}).get("search")
    if not hits:
        return {"error": "no results"}
    return {"results": [{"title": h["title"]} for h in hits]}


def wiki_page(title):
    d = _get("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_"), safe=""))
    if "extract" not in d:
        return {"error": f"page not found: {title}"}
    return {"title": d.get("title", title), "summary": d["extract"][:300]}


_S = {"type": "string"}
_N = {"type": "number"}


def _mk(name, fn, latency, desc, props):
    return Tool(name, _timed(name, fn), True, latency, desc,
                {"type": "object", "properties": props, "required": list(props)})


REAL_TOOLS = {t.name: t for t in [
    _mk("geocode_city", geocode_city, 0.4, "Look up a city's latitude and longitude by name.", {"name": _S}),
    _mk("get_forecast", get_forecast, 0.2, "Get the next 3 days' maximum temperature (C) for a latitude and longitude.",
        {"lat": _N, "lon": _N}),
    _mk("wiki_search", wiki_search, 0.4, "Search Wikipedia and return the top 3 matching page titles.", {"query": _S}),
    _mk("wiki_page", wiki_page, 0.2, "Get the opening summary of a Wikipedia page by exact title.", {"title": _S}),
]}
