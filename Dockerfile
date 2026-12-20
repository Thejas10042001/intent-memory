# Build and run the read-only MCP server from this repository.
# Glama builds this file to index the server; nothing here writes to the store.
FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml README.md /app/
COPY scripts /app/scripts
COPY SKILL.md /app/SKILL.md

RUN pip install --no-cache-dir .

ENV INTENT_HOME=/data
VOLUME ["/data"]

# stdio transport: the client speaks JSON-RPC on stdin/stdout.
ENTRYPOINT ["intent-memory"]
