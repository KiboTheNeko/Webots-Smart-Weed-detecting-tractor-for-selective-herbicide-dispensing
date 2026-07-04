"""Simple script to verify CUDA availability and report VRAM.

Usage: python verify_gpu.py

Exits with 0 on success or if running CPU-only mode.
Exits with non-zero if PyTorch is missing.
"""
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

try:
    import torch
except ImportError:
    logging.error("PyTorch is not installed in this environment.")
    sys.exit(1)

logging.info(f"PyTorch version: {torch.__version__}")

if not torch.cuda.is_available():
    logging.warning("CUDA is not available. Running in CPU mode.")
    sys.exit(0)

count = torch.cuda.device_count()
logging.info(f"CUDA is available. {count} device(s) detected.")
for i in range(count):
    props = torch.cuda.get_device_properties(i)
    total_gb = props.total_memory / (1024 ** 3)
    logging.info(
        f"  [{i}] {props.name} - {total_gb:.2f} GB VRAM (capability {props.major}.{props.minor})"
    )

# Simple allocation check (small tensor)
# Note: may fail if GPU compute capability is incompatible with PyTorch version
try:
    torch.zeros((1, 1), device="cuda")
    logging.info("Successfully allocated a tensor on the GPU.")
except RuntimeError as e:
    if "not found" in str(e).lower() or "no kernel image" in str(e).lower():
        logging.warning(
            f"GPU detected but not compatible with this PyTorch build. "
            f"Error: {str(e)[:100]}... "
            f"Consider using CPU mode or updating PyTorch version."
        )
        sys.exit(0)  # Exit gracefully for incompatible GPU
    else:
        logging.error(f"Failed to allocate on GPU: {e}")
        sys.exit(1)

sys.exit(0)
