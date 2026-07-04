"""Export trained PyTorch model to TorchScript format.

Converts a standard PyTorch model to an optimized TorchScript format suitable
for inference and deployment. Includes verification and size reporting.
"""
import argparse
from pathlib import Path
import torch
import torch.nn as nn

from utils import setup_logger, log_info, log_error


def export_to_torchscript(
    model_path: Path,
    output_path: Path,
    device: str = "cpu",
    logger=None
) -> bool:
    """Export PyTorch model to TorchScript format.
    
    Args:
        model_path: Path to the trained model (.pth file)
        output_path: Path to save the TorchScript model (.pt file)
        device: Device to load model on ("cpu" or "cuda")
        logger: Logger instance
        
    Returns:
        True if export successful, False otherwise
    """
    if logger is None:
        logger = setup_logger(__name__)
    
    # Check if model file exists
    if not model_path.exists():
        log_error(logger, f"Model file not found: {model_path}")
        return False
    
    try:
        log_info(logger, f"Loading model from {model_path}")
        
        # Load the model (weights_only=False to support custom model classes)
        model = torch.load(model_path, map_location=device, weights_only=False)
        model.eval()
        
        log_info(logger, "Model loaded successfully")
        log_info(logger, f"Model architecture:\n{model}")
        
        # Create dummy input for tracing (assumes MobileNetV3-like input: [batch, 3, 224, 224])
        # Adjust shape based on your actual model input
        dummy_input = torch.randn(1, 3, 224, 224, device=device)
        log_info(logger, f"Dummy input shape: {dummy_input.shape}")
        
        # Trace the model
        log_info(logger, "Tracing model with torch.jit.trace...")
        traced_model = torch.jit.trace(model, dummy_input)
        
        log_info(logger, "Model tracing completed")
        
        # Save the scripted model
        output_path.parent.mkdir(parents=True, exist_ok=True)
        torch.jit.save(traced_model, str(output_path))
        
        log_info(logger, f"Model exported to {output_path}")
        
        # Verify the exported model loads correctly
        log_info(logger, "Verifying exported model...")
        loaded_scripted = torch.jit.load(str(output_path), map_location=device)
        
        # Test inference with dummy input
        with torch.no_grad():
            output = loaded_scripted(dummy_input)
        
        log_info(logger, f"Verification successful. Output shape: {output.shape}")
        
        # Get file sizes
        original_size_mb = model_path.stat().st_size / (1024 ** 2)
        scripted_size_mb = output_path.stat().st_size / (1024 ** 2)
        
        log_info(logger, f"Original model size: {original_size_mb:.2f} MB")
        log_info(logger, f"TorchScript model size: {scripted_size_mb:.2f} MB")
        log_info(logger, f"Size reduction: {(1 - scripted_size_mb/original_size_mb)*100:.1f}%")
        
        # Print info to console as well
        print("\n" + "="*60)
        print("TORCHSCRIPT EXPORT SUCCESSFUL")
        print("="*60)
        print(f"Original model:    {original_size_mb:.2f} MB")
        print(f"TorchScript model: {scripted_size_mb:.2f} MB")
        print(f"Size reduction:    {(1 - scripted_size_mb/original_size_mb)*100:.1f}%")
        print(f"Output:            {output_path}")
        print("="*60 + "\n")
        
        return True
        
    except FileNotFoundError as e:
        log_error(logger, f"File error: {e}")
        return False
    except RuntimeError as e:
        log_error(logger, f"Runtime error during export: {e}")
        return False
    except Exception as e:
        log_error(logger, f"Unexpected error: {e}", exc_info=True)
        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Export trained PyTorch model to TorchScript"
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("models/best_model.pth"),
        help="Path to saved model (default: models/best_model.pth)"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("models/model_scripted.pt"),
        help="Path to save TorchScript model (default: models/model_scripted.pt)"
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cpu",
        choices=["cpu", "cuda"],
        help="Device to use for export (default: cpu)"
    )
    
    args = parser.parse_args()
    
    # Setup logger (use export.log for this task)
    logger = setup_logger(__name__, log_file="export.log")
    
    # Resolve paths
    script_dir = Path(__file__).parent
    model_path = (script_dir / args.model).resolve()
    output_path = (script_dir / args.output).resolve()
    
    log_info(logger, "="*60)
    log_info(logger, "Starting model export to TorchScript")
    log_info(logger, "="*60)
    log_info(logger, f"Model input:  {model_path}")
    log_info(logger, f"Model output: {output_path}")
    log_info(logger, f"Device:       {args.device}")
    
    # Perform export
    success = export_to_torchscript(model_path, output_path, args.device, logger)
    
    if success:
        log_info(logger, "Export completed successfully")
        return 0
    else:
        log_error(logger, "Export failed")
        return 1


if __name__ == "__main__":
    exit(main())
