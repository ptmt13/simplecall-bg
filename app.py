import io
from flask import Flask, request, send_file, jsonify
from PIL import Image

app = Flask(__name__)
_session = None

def get_session():
    global _session
    if _session is None:
        from rembg import new_session
        _session = new_session("u2netp")
    return _session

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": "u2netp"})

@app.route("/remove-bg", methods=["POST"])
def remove_bg():
    raw = request.get_data()
    if not raw and "file" in request.files:
        raw = request.files["file"].read()
    if not raw:
        return jsonify({"error": "No image data"}), 400
    try:
        from rembg import remove
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
        img.thumbnail((512, 512), Image.LANCZOS)
        out = remove(img, session=get_session())
        buf = io.BytesIO()
        out.save(buf, format="PNG")
        buf.seek(0)
        return send_file(buf, mimetype="image/png")
    except Exception as e:
        return jsonify({"error": str(e)}), 500
