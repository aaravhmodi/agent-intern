FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.8 /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
RUN /app/.venv/bin/python -m playwright install --with-deps chromium
COPY src ./src
RUN uv sync --frozen --no-dev

EXPOSE 8765
CMD ["/app/.venv/bin/uvicorn", "internship_agent.dashboard.app:app", "--host", "0.0.0.0", "--port", "8765"]
