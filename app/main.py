"""Minimal Flask application for the Reliable HTTP Service."""

import os

from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    """Return the service name and its current status."""
    return jsonify(message="Reliable HTTP Service", status="running"), 200


@app.get("/health")
def health():
    """Report that the application is healthy."""
    return jsonify(status="healthy"), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
