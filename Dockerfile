# Production image for the Streamlit app.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install dependencies first so this layer is cached between code changes.
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app/ app/
COPY src/ src/
COPY data/ data/
COPY models/ models/

# Hosts like Render and Cloud Run set PORT; default to Streamlit's 8501 locally.
ENV PORT=8501
EXPOSE 8501

# Health check for hosts that support it.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request,os; urllib.request.urlopen(f'http://localhost:{os.environ.get(\"PORT\",\"8501\")}/_stcore/health')" || exit 1

CMD streamlit run app/app.py --server.port=${PORT} --server.address=0.0.0.0 --server.headless=true
