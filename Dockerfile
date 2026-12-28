FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY tests ./tests
RUN python -m pip install --no-cache-dir . pytest
COPY docs ./docs
COPY results ./results
CMD ["python", "-m", "agentic_eval_bench.run"]
