FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml .
COPY epub_converter/ epub_converter/

RUN pip install --no-cache-dir .

WORKDIR /data

ENTRYPOINT ["epub-convert"]
