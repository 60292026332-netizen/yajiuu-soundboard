"""
野獣先輩サウンドボード - Webアプリ版
Render デプロイ対応版

sounds フォルダは static/sounds/ に配置
"""

import os
import json
from flask import Flask, render_template, send_from_directory, jsonify, request

app = Flask(__name__)

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
SOUNDS_DIR  = os.path.join(BASE_DIR, "static", "sounds")
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")
SUPPORTED_EXT = {".mp3", ".wav", ".ogg", ".flac", ".m4a"}


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"labels": {}}


def save_config(config):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def scan_sounds():
    if not os.path.isdir(SOUNDS_DIR):
        return []
    result = []
    for name in sorted(os.listdir(SOUNDS_DIR)):
        ext = os.path.splitext(name)[1].lower()
        if ext in SUPPORTED_EXT:
            result.append(name)
    return result


@app.route("/")
def index():
    config = load_config()
    files  = scan_sounds()
    sounds = []
    for name in files:
        label = config.get("labels", {}).get(name, os.path.splitext(name)[0])
        sounds.append({"filename": name, "label": label})
    return render_template("index.html", sounds=sounds)


@app.route("/sounds/<filename>")
def serve_sound(filename):
    return send_from_directory(SOUNDS_DIR, filename)


@app.route("/api/sounds")
def api_sounds():
    config = load_config()
    files  = scan_sounds()
    sounds = []
    for name in files:
        label = config.get("labels", {}).get(name, os.path.splitext(name)[0])
        sounds.append({"filename": name, "label": label})
    return jsonify(sounds)


@app.route("/api/rename", methods=["POST"])
def api_rename():
    data     = request.get_json()
    filename = data.get("filename", "")
    label    = data.get("label", "").strip()
    if not filename or not label:
        return jsonify({"ok": False}), 400
    config = load_config()
    config.setdefault("labels", {})[filename] = label
    save_config(config)
    return jsonify({"ok": True})


if __name__ == "__main__":
    import socket
    hostname = socket.gethostname()
    try:
        ip = socket.gethostbyname(hostname)
    except Exception:
        ip = "localhost"
    print("=" * 50)
    print("🦁 野獣先輩サウンドボード Web版 起動中")
    print(f"   PC:     http://localhost:5000")
    print(f"   スマホ: http://{ip}:5000")
    print("=" * 50)
    os.makedirs(SOUNDS_DIR, exist_ok=True)
    app.run(host="0.0.0.0", port=5000, debug=False)
