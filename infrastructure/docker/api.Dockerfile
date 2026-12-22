FROM node:24-bookworm-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-fund --no-audit
COPY frontend/ ./
RUN npm run build && chmod -R a+rX dist

FROM python:3.12-slim-bookworm
WORKDIR /opt/doxa
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY constraints.txt ./
COPY ai-engine/ ./ai-engine/
COPY backend/python-api/ ./backend/python-api/
# Keep the API at its source path so app.main can locate frontend/dist.
RUN python -m pip install --no-cache-dir -c constraints.txt ./ai-engine -e ./backend/python-api \
    && python -m pip check \
    && chmod -R a+rX backend/python-api
COPY --from=web /web/dist ./frontend/dist
USER 10001:10001
EXPOSE 8765
HEALTHCHECK --interval=15s --timeout=4s --start-period=5s --retries=3 \
    CMD ["python", "-c", "from http.client import HTTPConnection; c = HTTPConnection('127.0.0.1', 8765, timeout=2); c.request('GET', '/health'); exit(c.getresponse().status != 200)"]
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8765", "--no-access-log"]
