FROM python:3.13-slim AS builder
WORKDIR /build
COPY pyproject.toml .
RUN pip install --no-cache-dir --prefix=/install .

FROM python:3.13-slim
WORKDIR /app
COPY --from=builder /install /usr/local
COPY alembic.ini .
COPY migrations ./migrations
COPY app ./app
EXPOSE 8003
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8003"]
