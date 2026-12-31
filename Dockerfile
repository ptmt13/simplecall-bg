FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN python -c "import urllib.request; urllib.request.urlretrieve('https://github.com/danielgatis/rembg/releases/download/v0.0.0/silueta.onnx', '/app/silueta.onnx')"

COPY app.py .
CMD ["sh", "-c", "python -m gunicorn -w 1 --threads 1 --timeout 120 -b 0.0.0.0:${PORT:-10000} app:app"]
