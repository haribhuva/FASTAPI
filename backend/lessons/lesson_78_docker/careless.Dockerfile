# DO NOT USE IN PRODUCTION. It works, and it has six mistakes.
FROM python:latest
WORKDIR /library
COPY . .
ENV LIBRARY_DATABASE_PASSWORD=not-a-real-password
RUN pip install uv && uv sync
EXPOSE 8000
CMD uv run uvicorn app.main:app --host 0.0.0.0 --reload
