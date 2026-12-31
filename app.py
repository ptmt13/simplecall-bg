import io
import numpy as np
import onnxruntime as ort
from flask import Flask, request, send_file, jsonify
from PIL import Image

app = Flask(__name__)

_opts = ort.SessionOptions()
_opts.intra_op_num_threads = 1
_opts.inter_op_num_threads = 1
_session = ort.InferenceSession("/app/silueta.onnx", _opts, providers=["CPUExecutionProvider"])
_input_name = _session.get_inputs()[0].name

def remove_bg_silueta(img: Image.Image) -> Image.Image:
    orig_w, orig_h = img.size
    resized = img.convert("RGB").resize((320, 320), Image.BILINEAR)
    arr = np.asarray(resized, dtype=np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    arr = (arr - mean) / std
    inp = np.transpose(arr, (2, 0, 1))[np.newaxis, ...]

    pred = _session.run(None, {_input_name: inp})[0][0, 0]
    p_min, p_max = pred.min(), pred.max()
    if p_max - p_min > 1e-6:
        pred = (pred - p_min) / (p_max - p_min)

    mask = Image.fromarray((pred * 255).astype(np.uint8)).resize((orig_w, orig_h), Image.BILINEAR)
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model": "silueta"})

@app.route("/remove-bg", methods=["POST"])
def remove_bg():
    raw = request.get_data()
    if not raw and "file" in request.files:
        raw = request.files["file"].read()
    if not raw:
        return jsonify({"error": "No image data"}), 400
    try:
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
        img.thumbnail((512, 512), Image.LANCZOS)
        out = remove_bg_silueta(img)
        buf = io.BytesIO()
        out.save(buf, format="PNG")
        buf.seek(0)
        return send_file(buf, mimetype="image/png")
    except Exception as e:
        return jsonify({"error": str(e)}), 500
