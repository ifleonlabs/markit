# markit CLI image. (Created for later testing — not yet verified.)
# Run with a mounted site dir, e.g.:
#   docker run --rm -v "$PWD:/site" -w /site markit:local build
#   docker run --rm -p 8000:8000 -v "$PWD:/site" -w /site markit:local serve --host 0.0.0.0
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

# README.md is required because pyproject declares it as the project readme.
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
RUN uv sync --frozen --no-dev

ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000
ENTRYPOINT ["markit"]
CMD ["--help"]
