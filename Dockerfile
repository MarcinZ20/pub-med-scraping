FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y gcc libxml2-dev libxslt-dev

COPY . .

RUN pip install --no-cache-dir fastapi uvicorn requests beautifulsoup4 lxml streamlit

EXPOSE 8000 8001 8501