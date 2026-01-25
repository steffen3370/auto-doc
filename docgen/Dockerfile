FROM python:3.12-slim

RUN pip install --no-cache-dir requests

WORKDIR /app
COPY docgen.py /app/docgen.py

CMD ["python", "/app/docgen.py"]
