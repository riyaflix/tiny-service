from flask import Flask, jsonify
from datetime import datetime, timezone

app = Flask(__name__)

@app.get("/health")
def health():
    return jsonify(status="ok")

@app.get("/time")
def time():
    return jsonify(time=datetime.now(timezone.utc).isoformat())
