# Webots Smart Weed detecting tractor for selective herbicide dispensing

[![Watch the demonstration video](https://img.shields.io/badge/YouTube-Project%20Demonstration-red?style=for-the-badge&logo=youtube)](https://youtu.be/GySBZIrGHw0)

**Project Demonstration Video:** [Watch on YouTube](https://youtu.be/GySBZIrGHw0)

---

This repository extension provides a minimal development container tailored for a simple
PyTorch-based classification pipeline (MobileNetV3-small) that integrates with Webots.

## Features

- Base image: `python:3.10-slim` (under 2 GB total size)
- Optional GPU support via PyTorch CUDA wheels (no full CUDA toolkit)
- Minimal dependencies: `torch`, `opencv-python-headless`, `numpy`
- Verification script for runtime GPU detection and VRAM reporting
- Designed for easy mounting into a Webots project workspace

## Files

| File | Purpose |
|------|---------|
| `.devcontainer/Dockerfile` | Build instructions for the container image |
| `.devcontainer/devcontainer.json` | VS Code configuration to launch container |
| `requirements.txt` | Python package list for pip |
| `verify_gpu.py` | Script to test CUDA availability and log VRAM |
| `README.md` | Setup and cleanup instructions (this document) |

## Building the Container

From the workspace root, you can build the image via Docker directly:

```bash
# CPU-only build (default)
docker build -f .devcontainer/Dockerfile -t ml-dev .

# GPU-enabled build (requires host with appropriate drivers)
docker build -f .devcontainer/Dockerfile --build-arg CUDA=true -t ml-dev:gpu .
```

Or open the repository in **VS Code** and choose **Reopen in Container**. To enable
GPU support, add the build argument in `.devcontainer/devcontainer.json`:

```json
"build": {
    "dockerfile": "Dockerfile",
    "args": { "CUDA": "true" }
}
```

## Verifying GPU Support

Inside the running container (either via `docker run` or within VS Code terminal):

```bash
python verify_gpu.py
```

- If CUDA is unavailable, the script will log a warning and exit normally.
- On a GPU-capable host the script prints device count, names, VRAM, and confirms
  it can allocate a tensor on the GPU.

## Cleanup

To remove build artifacts and reclaim space:

```bash
# stop and remove any containers
docker ps -a --filter "ancestor=ml-dev" -q | xargs -r docker rm -f
# delete images
docker rmi ml-dev ml-dev:gpu
# prune unused data (careful, this removes all dangling images/containers)
docker system prune -a
```

## Integrating with Webots

1. Mount your Webots project directory into `/home/devuser/workspace` as configured in
   `devcontainer.json`.
2. Run your inference/controller scripts inside the container; GPU support will be
   available if built with `CUDA=true`.
3. You may use the container for lightweight training or evaluation once sample code
   is added (not included yet).

> ⚠️ This configuration does **not** install Webots itself. Webots should be installed
> on the host or inside another container and communicated with via network or file
> sharing as appropriate.

---
Happy coding! 🚜💡