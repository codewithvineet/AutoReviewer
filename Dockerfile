FROM python:3.12-slim

# git: needed to clone target repos
# docker.io: gives us the docker CLI, which talks to the HOST's Docker
# daemon via the mounted socket (see docker-compose.yml) — this is how
# the app spins up its sandboxed test-runner containers from inside
# its own container ("Docker-outside-of-Docker").
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

# Install uv (the project's actual package manager — pyproject.toml/uv.lock
# are the source of truth, not requirements.txt, which is just kept around
# as a reference file and can drift out of sync).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY . .

EXPOSE 8501

CMD ["uv", "run", "streamlit", "run", "dashboard/streamlit_app.py", "--server.address=0.0.0.0"]