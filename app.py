import io
from flask import Flask, request, send_file, jsonify
from PIL import Image
from rembg import remove, new_session

app = Flask(__name__)
session = new_session("u2netp")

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
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
        # Giới hạn 512px để tiết kiệm RAM trên Render Free & trả kết quả nhanh (~1-2s)
        img.thumbnail((512, 512), Image.LANCZOS)
        out = remove(img, session=session)
        buf = io.BytesIO()
        out.save(buf, format="PNG")
        buf.seek(0)
        return send_file(buf, mimetype="image/png")
    except Exception as e:
        return jsonify({"error": str(e)}), 500
