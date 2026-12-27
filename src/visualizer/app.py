"""Minimal 3D visualizer for A2 Euler circuits and B1 vertex coloring."""

from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

from algorithms import graph_facts, run_coloring, run_euler, run_planar

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=str(ROOT / "static"), static_url_path="")


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/facts")
def api_facts():
    payload = request.get_json(force=True, silent=True) or {}
    try:
        result = graph_facts(payload.get("matrix", []), bool(payload.get("directed", False)))
        return jsonify(result)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/euler")
def api_euler():
    payload = request.get_json(force=True, silent=True) or {}
    try:
        result = run_euler(payload.get("matrix", []), bool(payload.get("directed", False)))
        return jsonify(result)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/planar")
def api_planar():
    payload = request.get_json(force=True, silent=True) or {}
    try:
        result = run_planar(payload.get("matrix", []), bool(payload.get("directed", False)))
        return jsonify(result)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/color")
def api_color():
    payload = request.get_json(force=True, silent=True) or {}
    try:
        result = run_coloring(payload.get("matrix", []), str(payload.get("method", "dsatur")))
        return jsonify(result)
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


if __name__ == "__main__":
    print("Visualizer running at http://127.0.0.1:8765")
    app.run(host="127.0.0.1", port=8765, debug=False)
