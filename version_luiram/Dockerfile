FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# build-essential: faiss-cpu wheels; poppler-utils: optional PDF tooling
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
COPY . .

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

EXPOSE 8080

# Single worker: FAISS/data dirs are local filesystem (avoid multi-process races)
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8080"]
