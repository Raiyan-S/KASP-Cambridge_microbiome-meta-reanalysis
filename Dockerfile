# ---------------------------------------------------------------------------
# Reproducible environment for the re-analysis.
#
# The raw data (~3 GB) is NOT baked into the image — it is mounted at runtime
# (see docker-compose.yml or the `docker run -v` command in the README), so the
# image stays small and the data stays where you downloaded it.
# ---------------------------------------------------------------------------
FROM python:3.10-slim-bookworm

# Matplotlib renders headless with its bundled fonts; no extra system libs are
# required because every dependency ships a manylinux wheel for CPython 3.10.
ENV PIP_NO_CACHE_DIR=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg

WORKDIR /project

# Install dependencies first so this layer is cached across code changes.
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy the project. Large/generated/third-party paths are excluded by
# .dockerignore, so this does not pull in the 2.5 GB of raw data.
COPY . .

EXPOSE 8888

# Launch Jupyter Lab. Token/password are disabled for convenient LOCAL use only
# — do not expose this port to an untrusted network.
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", \
     "--allow-root", "--ServerApp.token=", "--ServerApp.password="]
