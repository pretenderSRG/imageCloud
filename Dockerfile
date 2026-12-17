FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.7 /uv /bin/uv
ENV PYTHONUNBUFFERED=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

COPY backend ./backend
ENV PATH="/app/.venv/bin:$PATH"

WORKDIR /app/backend
EXPOSE 8000
CMD ["python", "main.py"]