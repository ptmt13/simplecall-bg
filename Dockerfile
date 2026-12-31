FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN python -c "import urllib.request; urllib.request.urlretrieve('https://github.com/danielgatis/rembg/releases/download/v0.0.0/silueta.onnx', '/app/silueta.onnx')"

RUN python -c "import urllib.request; urllib.request.urlretrieve('https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2netp.onnx', '/app/u2netp.onnx')"

COPY app.py .
CMD ["sh", "-c", "gunicorn -w 1 --threads 1 --timeout 120 -b 0.0.0.0:${PORT:-10000} app:app"]
