FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN python -c "import urllib.request; urllib.request.urlretrieve('https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx', '/app/isnet-general-use.onnx')"

COPY app.py .
EXPOSE 8000
CMD ["sh", "-c", "python -m gunicorn -w 1 --threads 2 --timeout 120 -b 0.0.0.0:${PORT:-8000} app:app"]
