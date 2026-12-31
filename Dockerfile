FROM python:3.11-slim

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Tải sẵn model u2netp lúc build để chạy nhanh và không phải tải lại khi container khởi động
RUN python -c "from rembg import new_session; new_session('u2netp')"

COPY app.py .
EXPOSE 8000
CMD ["gunicorn", "-w", "1", "--threads", "2", "--timeout", "120", "-b", "0.0.0.0:8000", "app:app"]
