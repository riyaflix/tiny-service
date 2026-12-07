from flask import Flask, jsonify
from datetime import datetime, timezone

app = Flask(__name__)


@app.get("/")
def index():
    return "<h1>🐣 This is a tiny app</h1><p>Try <a href='/health'>/health</a> or <a href='/time'>/time</a></p>"


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/time")
def time():
    return jsonify(time=datetime.now(timezone.utc).isoformat())