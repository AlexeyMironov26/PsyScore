FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PS_OUT=/data/ps_out PS_REGISTRY=/data/ps_registry
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY parser.py service.py pipeline.py run_e1.py gold_registry.py ./
RUN mkdir -p /data/ps_out /data/ps_registry
VOLUME ["/data/ps_out", "/data/ps_registry"]
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "service:app", "--host", "0.0.0.0", "--port", "8000"]
