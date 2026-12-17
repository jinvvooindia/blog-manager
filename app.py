import json
import os
from flask import Flask, jsonify

from naver_rss import fetch_rss

app = Flask(__name__)

DATA_DIR = os.environ.get("DATA_DIR", ".")
CACHE_FILE = os.path.join(DATA_DIR, "naver_rss_cache.json")


def load_or_fetch(force: bool = False) -> dict:
    if not force and os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                cached = json.load(f)
            if cached.get("posts"):
                return cached
        except Exception:
            pass

    data = fetch_rss()
    if data.get("posts"):
        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
        except Exception:
            pass
        return data

    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return data


@app.get("/api/load")
def api_load():
    # Fetch live on load so new posts appear; fallback to cache if network fails
    data = load_or_fetch(force=True)
    return jsonify(data)


@app.get("/api/refresh")
def api_refresh():
    data = load_or_fetch(force=True)
    return jsonify(data)
