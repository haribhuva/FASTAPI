# The recipe for the box of the app. Lesson 78 explains each line.
#     docker build --tag smart-library .

# First box: here we install the packages. It is thrown away afterwards.
FROM python:3.14.11-slim-trixie AS packages
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
WORKDIR /library
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
# Only these two files. So a change of our code does not install everything again.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

# Second box: only what the app needs to run.
FROM python:3.14.11-slim-trixie
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin library
WORKDIR /library
COPY --from=packages /library/.venv ./.venv
COPY alembic.ini ./
COPY migrations ./migrations
COPY app ./app
ENV PATH="/library/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
# Whoever breaks into the app is not the administrator of the box.
USER 10001
EXPOSE 8000
# A list, and no text: then the signal to stop reaches Uvicorn itself.
# 8 seconds are less than the 10 that Docker waits (lesson 75).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", \
     "--no-proxy-headers", "--no-access-log", "--timeout-graceful-shutdown", "8"]
