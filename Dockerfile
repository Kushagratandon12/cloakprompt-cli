# CloakPrompt HTTP API (repo source includes cloakprompt.api; PyPI wheel does not).
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

WORKDIR /app

ENV UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    CLOAKPROMPT_API_HOST=0.0.0.0 \
    CLOAKPROMPT_API_PORT=8000

COPY pyproject.toml uv.lock README.md setup.py ./
COPY cloakprompt ./cloakprompt

# Editable install keeps cloakprompt.api importable (that subpackage is omitted from the PyPI wheel).
RUN uv sync --frozen --group api --no-group dev

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD uv run python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

CMD ["uv", "run", "python", "-m", "cloakprompt.api.main"]