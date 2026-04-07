"""Simple Flask app that calls Claude API. Tests that env vars reach the container."""

import os
import httpx
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def index():
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    has_key = "yes" if key.startswith("sk-") else "no"
    return f"""
    <html><body style="font-family: system-ui; max-width: 600px; margin: 40px auto;">
    <h1>Claude Test</h1>
    <p>ANTHROPIC_API_KEY present: <strong>{has_key}</strong></p>
    <p><a href="/ask">Ask Claude a question</a></p>
    </body></html>
    """

@app.route("/ask")
def ask():
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key:
        return jsonify({"error": "ANTHROPIC_API_KEY not set"}), 500

    resp = httpx.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 100,
            "messages": [{"role": "user", "content": "Say hello in exactly 5 words."}],
        },
        timeout=15,
    )

    if resp.status_code != 200:
        return jsonify({"error": f"Claude API {resp.status_code}: {resp.text}"}), 500

    data = resp.json()
    text = data["content"][0]["text"]
    return jsonify({"response": text, "env_var_works": True})

@app.route("/health")
def health():
    return jsonify({"status": "healthy", "has_key": bool(os.environ.get("ANTHROPIC_API_KEY"))})
