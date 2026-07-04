"""Quick test of the export_model.py pipeline with a dummy model.

This creates a temporary model for testing the export functionality.
"""
import torch
import torch.nn as nn
from pathlib import Path
from export_model import export_to_torchscript
from utils import setup_logger, log_info


class SimpleModel(nn.Module):
    """Dummy model for testing export pipeline."""
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        self.classifier = nn.Linear(32, 3)  # 3 classes: crop, soil, weed
    
    def forward(self, x):
        x = self.features(x)
        x = x.view(x.size(0), -1)
        x = self.classifier(x)
        return x


def create_dummy_model(model_path: Path) -> None:
    """Create a simple dummy model for testing export."""
    model = SimpleModel()
    model_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model, str(model_path))
    print(f"Dummy model saved to {model_path}")


def main():
    """Test the export pipeline."""
    logger = setup_logger(__name__, log_file="export.log")
    
    script_dir = Path(__file__).parent
    dummy_model_path = script_dir / "models" / "test_model.pth"
    scripted_output = script_dir / "models" / "test_model_scripted.pt"
    
    # Create dummy model for testing
    log_info(logger, "Creating dummy model for testing...")
    create_dummy_model(dummy_model_path)
    
    # Export to TorchScript
    log_info(logger, "Testing export pipeline...")
    success = export_to_torchscript(dummy_model_path, scripted_output, logger=logger)
    
    if success:
        log_info(logger, "TEST PASSED: Export pipeline works correctly")
        return 0
    else:
        log_info(logger, "TEST FAILED: Export pipeline encountered errors")
        return 1


if __name__ == "__main__":
    exit(main())
