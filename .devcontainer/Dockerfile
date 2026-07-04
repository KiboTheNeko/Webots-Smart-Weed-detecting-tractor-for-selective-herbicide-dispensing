# Minimal DevContainer for PyTorch + MobileNetV3-small classification
# Base image chosen for size; avoid full CUDA toolkit.
# Build argument `CUDA` controls whether to install CPU or CUDA-enabled PyTorch wheel.

ARG CUDA=false
FROM python:3.10-slim

# prevent prompts during package installs
ENV DEBIAN_FRONTEND=noninteractive

# Install minimal OS dependencies for pip, torch, and OpenCV headless
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        ca-certificates \
        wget \
        libglib2.0-0 \
        libsm6 \
        libxrender1 \
        git \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user (optional but good practice)
RUN useradd --create-home --shell /bin/bash devuser
WORKDIR /home/devuser
USER devuser

# Copy requirements and install; actual torch install will be handled via build arg index
COPY --chown=devuser:devuser requirements.txt /home/devuser/requirements.txt

# Set up pip index URL depending on CUDA argument
ARG TORCH_CUDA_URL="https://download.pytorch.org/whl/cpu"
RUN if [ "$CUDA" = "true" ] ; then \
        TORCH_CUDA_URL="https://download.pytorch.org/whl/cu118"; \
    fi && \
    python -m pip install --upgrade pip setuptools wheel && \
    pip install --no-cache-dir --index-url ${TORCH_CUDA_URL} -r requirements.txt

# Add the verification script to the container
COPY --chown=devuser:devuser verify_gpu.py /home/devuser/verify_gpu.py

# Default command does nothing; users can open shell or run scripts
CMD ["bash"]
